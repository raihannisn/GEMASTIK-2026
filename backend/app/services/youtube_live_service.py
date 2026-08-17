import logging
import re
import asyncio
from typing import Optional, Dict, List, Tuple
from datetime import datetime
import httpx
from app.config import get_settings

logger = logging.getLogger(__name__)


class YouTubeLiveService:
    """Service for monitoring YouTube Live Chat in real-time."""
    
    BASE_URL = "https://www.googleapis.com/youtube/v3"
    
    def __init__(self):
        self.settings = get_settings()
        self.api_key = self.settings.YOUTUBE_API_KEY
        self.client = None
    
    async def get_client(self) -> httpx.AsyncClient:
        """Get or create async HTTP client."""
        if self.client is None:
            self.client = httpx.AsyncClient(timeout=30.0)
        return self.client
    
    def extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID from YouTube URL."""
        patterns = [
            r'(?:youtube\.com\/(?:watch\?v=|live\/)|youtu\.be\/)([^&\n?#]+)',
            r'youtube\.com\/embed\/([^&\n?#]+)',
            r'youtube\.com\/v\/([^&\n?#]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                video_id = match.group(1)
                # Extract only the first 11 characters (video ID format)
                if len(video_id) >= 11:
                    video_id = video_id[:11]
                return video_id
        
        # Check if input is already a video ID (11 chars, possibly with parameters)
        # Extract the first 11 valid YouTube ID characters
        match = re.match(r'^([a-zA-Z0-9_-]{11})', url)
        if match:
            return match.group(1)
        
        return None
    
    async def validate_livestream(self, video_id: str) -> Tuple[bool, Optional[Dict]]:
        """
        Validate if video is currently live.
        
        Returns:
            (is_live, stream_info) tuple
        """
        if not self.api_key or self.api_key == "demo_key_for_local_run":
            logger.warning("YouTube API key not configured, returning demo data")
            return True, self._get_demo_stream_info(video_id)
        
        try:
            client = await self.get_client()
            
            # Get video details
            params = {
                'part': 'snippet,liveStreamingDetails',
                'id': video_id,
                'key': self.api_key
            }
            
            response = await client.get(f"{self.BASE_URL}/videos", params=params)
            response.raise_for_status()
            data = response.json()
            
            if not data.get('items'):
                return False, {"error": "Video not found"}
            
            video = data['items'][0]
            snippet = video.get('snippet', {})
            live_details = video.get('liveStreamingDetails', {})
            
            # Check if live
            is_live = 'endTime' not in live_details or live_details.get('endTime') is None
            
            if not is_live:
                return False, {"error": "Video is not currently live"}
            
            stream_info = {
                'video_id': video_id,
                'title': snippet.get('title', 'Unknown'),
                'channel': snippet.get('channelTitle', 'Unknown'),
                'channel_id': snippet.get('channelId'),
                'thumbnail': snippet.get('thumbnails', {}).get('high', {}).get('url'),
                'url': f"https://www.youtube.com/watch?v={video_id}",
                'live_chat_id': live_details.get('activeLiveChatId'),
                'start_time': live_details.get('actualStartTime'),
                'concurrent_viewers': live_details.get('concurrentViewers'),
            }
            
            if not stream_info['live_chat_id']:
                return False, {"error": "Live chat not available for this stream"}
            
            return True, stream_info
            
        except Exception as e:
            logger.error(f"Error validating livestream: {str(e)}")
            return False, {"error": str(e)}
    
    async def get_live_chat_messages(
        self,
        live_chat_id: str,
        page_token: Optional[str] = None
    ) -> Tuple[Optional[List[Dict]], Optional[str], Optional[int]]:
        """
        Get live chat messages.
        
        Returns:
            (messages, next_page_token, polling_interval_ms) tuple
        """
        if not self.api_key or self.api_key == "demo_key_for_local_run":
            logger.warning("Using demo data for live chat")
            return self._get_demo_messages(), None, 2000
        
        try:
            client = await self.get_client()
            
            params = {
                'liveChatId': live_chat_id,
                'part': 'snippet,authorDetails',
                'maxResults': 200,
                'key': self.api_key
            }
            
            if page_token:
                params['pageToken'] = page_token
            
            response = await client.get(
                f"{self.BASE_URL}/liveChat/messages",
                params=params
            )
            response.raise_for_status()
            data = response.json()
            
            messages = []
            for item in data.get('items', []):
                snippet = item.get('snippet', {})
                author_details = item.get('authorDetails', {})
                
                message = {
                    'message_id': item.get('id'),
                    'author': author_details.get('displayName', 'Unknown'),
                    'author_id': author_details.get('channelId'),
                    'author_thumbnail': author_details.get('profileImageUrl'),
                    'text': snippet.get('displayMessage', ''),
                    'published_at': snippet.get('publishedAt'),
                }
                messages.append(message)
            
            next_token = data.get('nextPageToken')
            polling_interval = data.get('pollingIntervalMillis', 2000)
            
            return messages, next_token, polling_interval
            
        except Exception as e:
            logger.error(f"Error getting live chat messages: {str(e)}")
            return None, None, None
    
    async def get_stream_info(self, video_id: str) -> Optional[Dict]:
        """Get current stream information."""
        is_live, info = await self.validate_livestream(video_id)
        return info if is_live else None
    
    async def close(self):
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()
    
    def _get_demo_stream_info(self, video_id: str) -> Dict:
        """Return demo stream info for testing."""
        return {
            'video_id': video_id,
            'title': '[DEMO] Live Gaming Session - Minecraft Speedrun',
            'channel': 'Demo Gaming Channel',
            'channel_id': 'UC_demo_channel',
            'thumbnail': 'https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg',
            'url': f'https://www.youtube.com/watch?v={video_id}',
            'live_chat_id': 'KiDEOGNlbWsvQkS0dEd1HnTq',
            'start_time': datetime.utcnow().isoformat(),
            'concurrent_viewers': 1234,
        }
    
    def _get_demo_messages(self) -> List[Dict]:
        """Return demo messages for testing."""
        return [
            {
                'message_id': 'demo_1',
                'author': 'GamerPro99',
                'author_id': 'UCdemo1',
                'author_thumbnail': 'https://yt3.ggpht.com/demo1',
                'text': 'Great stream! Keep it up!',
                'published_at': datetime.utcnow().isoformat(),
            },
            {
                'message_id': 'demo_2',
                'author': 'PromoBot',
                'author_id': 'UCdemo2',
                'author_thumbnail': 'https://yt3.ggpht.com/demo2',
                'text': 'BONUS DEPOSIT 100% - Klik link https://judositus.fake untuk bonus terbesar!',
                'published_at': datetime.utcnow().isoformat(),
            },
            {
                'message_id': 'demo_3',
                'author': 'CasualViewer',
                'author_id': 'UCdemo3',
                'author_thumbnail': 'https://yt3.ggpht.com/demo3',
                'text': 'Anjay mantap!',
                'published_at': datetime.utcnow().isoformat(),
            },
        ]


# Global instance
_youtube_live_service = None


def get_youtube_live_service() -> YouTubeLiveService:
    """Get YouTube Live Service instance."""
    global _youtube_live_service
    if _youtube_live_service is None:
        _youtube_live_service = YouTubeLiveService()
    return _youtube_live_service
