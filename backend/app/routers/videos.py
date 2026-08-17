import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.schemas.comment import (
    VideoAnalyzeRequest,
    VideoAnalyzeResponse,
    VideoResponse,
    AnalyticsResponse,
    ModelInfoResponse,
)
from app.models.database import get_db
from app.models.models import Video, Comment, VideoAnalytics, ModerationStatus
from app.services.youtube_service import YouTubeService
from app.services.prediction_service import PredictionService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/videos", tags=["videos"])


@router.post("/analyze", response_model=VideoAnalyzeResponse)
async def analyze_video(
    request: VideoAnalyzeRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze YouTube video and its comments.
    
    - Extract video ID from URL
    - Fetch video info from YouTube API
    - Fetch all comments
    - Run prediction on each comment
    - Save results to database
    """
    try:
        # Extract video ID
        video_id = YouTubeService.extract_video_id(request.url)
        if not video_id:
            raise HTTPException(
                status_code=400,
                detail="Invalid YouTube URL or video ID"
            )
        
        # Check if video already exists
        existing_video = db.query(Video).filter(Video.video_id == video_id).first()
        
        # Get video info
        video_info = await YouTubeService.get_video_info(video_id)
        
        # Save or update video
        if existing_video:
            video = existing_video
            video.title = video_info['title']
            video.channel = video_info['channel']
            video.thumbnail = video_info['thumbnail']
        else:
            video = Video(
                video_id=video_id,
                title=video_info['title'],
                channel=video_info['channel'],
                channel_id=video_info['channel_id'],
                thumbnail=video_info['thumbnail'],
                url=request.url,
            )
            db.add(video)
            db.commit()
            db.refresh(video)
        
        # Get comments
        logger.info(f"Fetching comments for video: {video_id}")
        comments = await YouTubeService.get_all_comments(
            video_id,
            max_total_comments=request.max_comments
        )
        
        if not comments:
            raise HTTPException(
                status_code=400,
                detail="No comments found for this video"
            )
        
        # Process comments with model
        safe_count = 0
        suspected_count = 0
        blocked_count = 0
        total_risk_score = 0.0
        
        logger.info(f"Processing {len(comments)} comments with model")
        
        for comment_data in comments:
            # Check if comment already exists
            existing_comment = db.query(Comment).filter(
                Comment.comment_id == comment_data['comment_id']
            ).first()
            
            if existing_comment:
                continue
            
            # Run prediction
            prediction, confidence_score = PredictionService.predict(comment_data['text'])
            
            # Determine risk score (normalize confidence score to 0-1 range if available)
            risk_score = None
            if confidence_score is not None:
                # LinearSVC decision_function returns a raw score
                # We'll normalize it using sigmoid-like function for display
                risk_score = 1 / (1 + pow(2.718, -confidence_score))
            
            # Create comment record
            moderation_status = ModerationStatus.SUSPECTED_PROMOTION if prediction == "SUSPECTED_PROMOTION" else ModerationStatus.SAFE
            
            # Parse published_at from ISO 8601 string to datetime object
            try:
                # Handle ISO 8601 format with 'Z' timezone indicator
                published_at_str = comment_data['published_at']
                if published_at_str.endswith('Z'):
                    published_at_str = published_at_str[:-1] + '+00:00'
                published_at_dt = datetime.fromisoformat(published_at_str)
            except (ValueError, AttributeError):
                # Fallback to current time if parsing fails
                published_at_dt = datetime.utcnow()
            
            comment = Comment(
                comment_id=comment_data['comment_id'],
                video_id=video.id,
                author=comment_data['author'],
                author_id=comment_data['author_id'],
                text=comment_data['text'],
                original_text=comment_data['text'],  # Store original for review
                published_at=published_at_dt,
                like_count=comment_data['like_count'],
                reply_count=comment_data['reply_count'],
                prediction=moderation_status,
                moderation_status=moderation_status,
                confidence_score=confidence_score,
                risk_score=risk_score,
            )
            
            db.add(comment)
            
            # Update counters
            if moderation_status == ModerationStatus.SAFE:
                safe_count += 1
            else:
                suspected_count += 1
            
            if risk_score is not None:
                total_risk_score += risk_score
        
        # Commit all comments
        db.commit()
        
        # Calculate statistics
        total_comments = len(comments)
        blocked_count = suspected_count  # In this implementation, suspected = blocked
        detection_rate = (suspected_count / total_comments * 100) if total_comments > 0 else 0
        average_risk_score = (total_risk_score / total_comments) if total_comments > 0 else 0
        
        # Update video total comments
        video.total_comments = total_comments
        db.commit()
        
        # Save analytics
        analytics = VideoAnalytics(
            video_id=video.id,
            total_comments=total_comments,
            safe_comments=safe_count,
            suspected_comments=suspected_count,
            blocked_comments=blocked_count,
            detection_rate=detection_rate,
            average_risk_score=average_risk_score,
        )
        db.add(analytics)
        db.commit()
        
        logger.info(f"Analysis complete: {safe_count} safe, {suspected_count} suspected")
        
        return VideoAnalyzeResponse(
            video_id=video_id,
            title=video.title,
            channel=video.channel,
            total_comments_analyzed=total_comments,
            safe_comments=safe_count,
            suspected_comments=suspected_count,
            blocked_comments=blocked_count,
            detection_rate=detection_rate,
            average_risk_score=average_risk_score,
            analyzed_at=video.analyzed_at,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error analyzing video: {str(e)}")


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(video_id: str, db: Session = Depends(get_db)):
    """Get video information."""
    video = db.query(Video).filter(Video.video_id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


@router.get("", response_model=List[VideoResponse])
async def list_videos(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List all analyzed videos."""
    videos = db.query(Video).offset(skip).limit(limit).all()
    return videos


@router.delete("/{video_id}")
async def delete_video(video_id: str, db: Session = Depends(get_db)):
    """Delete a video and its comments."""
    video = db.query(Video).filter(Video.video_id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    db.delete(video)
    db.commit()
    return {"message": "Video deleted successfully"}
