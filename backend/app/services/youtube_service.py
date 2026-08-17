import logging
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import httpx
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class YouTubeService:
    """Service for YouTube Data API integration."""
    
    BASE_URL = "https://www.googleapis.com/youtube/v3"
    
    @staticmethod
    def extract_video_id(url: str) -> Optional[str]:
        """
        Extract video ID from YouTube URL.
        Supports various URL formats:
        - https://www.youtube.com/watch?v=VIDEO_ID
        - https://youtu.be/VIDEO_ID
        - VIDEO_ID (direct)
        """
        # Direct video ID
        if len(url) == 11 and re.match(r'^[a-zA-Z0-9_-]{11}$', url):
            return url
        
        # youtube.com format
        if 'youtube.com' in url or 'youtu.be' in url:
            patterns = [
                r'youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',
                r'youtu\.be/([a-zA-Z0-9_-]{11})',
                r'youtube\.com/embed/([a-zA-Z0-9_-]{11})',
            ]
            
            for pattern in patterns:
                match = re.search(pattern, url)
                if match:
                    return match.group(1)
        
        return None
    
    @staticmethod
    async def get_video_info(video_id: str) -> Dict:
        """
        Get video information from YouTube API.
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            Dictionary with video information
        """
        if not settings.YOUTUBE_API_KEY:
            raise ValueError("YOUTUBE_API_KEY is not configured")
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{YouTubeService.BASE_URL}/videos",
                    params={
                        'id': video_id,
                        'key': settings.YOUTUBE_API_KEY,
                        'part': 'snippet,statistics',
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                
                if not data.get('items'):
                    raise ValueError(f"Video not found: {video_id}")
                
                item = data['items'][0]
                snippet = item.get('snippet', {})
                statistics = item.get('statistics', {})
                
                return {
                    'video_id': video_id,
                    'title': snippet.get('title', ''),
                    'channel': snippet.get('channelTitle', ''),
                    'channel_id': snippet.get('channelId', ''),
                    'thumbnail': snippet.get('thumbnails', {}).get('high', {}).get('url', ''),
                    'description': snippet.get('description', ''),
                    'published_at': snippet.get('publishedAt', ''),
                    'view_count': int(statistics.get('viewCount', 0)),
                    'like_count': int(statistics.get('likeCount', 0)),
                    'comment_count': int(statistics.get('commentCount', 0)),
                    'comment_disabled': not statistics.get('commentCount'),
                }
        
        except httpx.HTTPError as e:
            logger.error(f"YouTube API error: {str(e)}")
            raise ValueError(f"Failed to fetch video info: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching video: {str(e)}")
            raise
    
    @staticmethod
    async def get_comments(
        video_id: str,
        max_results: int = 100,
        page_token: Optional[str] = None
    ) -> Tuple[List[Dict], Optional[str]]:
        """
        Get comments from YouTube video.
        
        Args:
            video_id: YouTube video ID
            max_results: Maximum number of comments (default: 100, max: 20 per API call)
            page_token: Pagination token
            
        Returns:
            Tuple of (comments list, next_page_token)
        """
        if not settings.YOUTUBE_API_KEY:
            raise ValueError("YOUTUBE_API_KEY is not configured")
        
        # YouTube API max results per page is 20
        page_size = min(max_results, 20)
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{YouTubeService.BASE_URL}/commentThreads",
                    params={
                        'videoId': video_id,
                        'key': settings.YOUTUBE_API_KEY,
                        'part': 'snippet',
                        'textFormat': 'plainText',
                        'maxResults': page_size,
                        'pageToken': page_token,
                        'order': 'relevance',
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                
                comments = []
                for item in data.get('items', []):
                    comment_snippet = item['snippet']['topLevelComment']['snippet']
                    comments.append({
                        'comment_id': item['snippet']['topLevelComment']['id'],
                        'author': comment_snippet.get('authorDisplayName', 'Unknown'),
                        'author_id': comment_snippet.get('authorChannelId', {}).get('value', ''),
                        'text': comment_snippet.get('textDisplay', ''),
                        'published_at': comment_snippet.get('publishedAt', ''),
                        'like_count': int(comment_snippet.get('likeCount', 0)),
                        'reply_count': int(item['snippet'].get('totalReplyCount', 0)),
                    })
                
                next_page_token = data.get('nextPageToken')
                
                return comments, next_page_token
        
        except httpx.HTTPError as e:
            logger.error(f"YouTube API error: {str(e)}")
            raise ValueError(f"Failed to fetch comments: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching comments: {str(e)}")
            raise
    
    @staticmethod
    async def get_all_comments(
        video_id: str,
        max_total_comments: int = 1000
    ) -> List[Dict]:
        """
        Get all comments from a video with pagination.
        
        Args:
            video_id: YouTube video ID
            max_total_comments: Maximum total comments to fetch
            
        Returns:
            List of all comments
        """
        all_comments = []
        page_token = None
        comments_fetched = 0
        
        while comments_fetched < max_total_comments:
            try:
                remaining = max_total_comments - comments_fetched
                comments, page_token = await YouTubeService.get_comments(
                    video_id,
                    max_results=min(20, remaining),
                    page_token=page_token
                )
                
                all_comments.extend(comments)
                comments_fetched += len(comments)
                
                if not page_token or len(comments) == 0:
                    break
            
            except Exception as e:
                logger.warning(f"Error fetching more comments: {str(e)}")
                break
        
        return all_comments
