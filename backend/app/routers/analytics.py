import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List

from app.schemas.comment import (
    CommentResponse,
    CommentMaskedResponse,
    AnalyticsResponse,
    ModeratorAction as ModeratorActionSchema,
    ModelInfoResponse,
)
from app.models.database import get_db
from app.models.models import (
    Comment,
    Video,
    VideoAnalytics,
    ModeratorAction,
    ModerationStatus,
)
from app.services.prediction_service import PredictionService
from datetime import datetime

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["analytics"])


@router.get("/videos/{video_id}/comments", response_model=List[CommentResponse])
async def get_video_comments(
    video_id: str,
    status: str = Query(None, description="Filter by status: ALL, SAFE, SUSPECTED, BLOCKED"),
    search: str = Query(None, description="Search in comment text"),
    sort: str = Query("recent", description="Sort by: recent, liked, risk"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get comments for a specific video with filtering and sorting."""
    
    # Get video
    video = db.query(Video).filter(Video.video_id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Build query
    query = db.query(Comment).filter(Comment.video_id == video.id)
    
    # Filter by status
    if status and status != "ALL":
        if status == "SAFE":
            query = query.filter(Comment.moderation_status == ModerationStatus.SAFE)
        elif status == "SUSPECTED":
            query = query.filter(Comment.moderation_status == ModerationStatus.SUSPECTED_PROMOTION)
        elif status == "BLOCKED":
            query = query.filter(Comment.moderation_status == ModerationStatus.BLOCKED)
    
    # Search
    if search:
        query = query.filter(Comment.text.ilike(f"%{search}%"))
    
    # Sort
    if sort == "liked":
        query = query.order_by(Comment.like_count.desc())
    elif sort == "risk":
        query = query.order_by(Comment.risk_score.desc())
    else:  # recent
        query = query.order_by(Comment.published_at.desc())
    
    # Pagination
    total = query.count()
    comments = query.offset(skip).limit(limit).all()
    
    return comments


@router.get("/videos/{video_id}/comments/{comment_id}")
async def get_comment_detail(
    video_id: str,
    comment_id: int,
    db: Session = Depends(get_db),
    show_original: bool = Query(False, description="Show original masked comment")
):
    """
    Get detailed information about a specific comment.
    
    If show_original is True, return the original text (for moderators).
    Otherwise, return masked text for suspected comments.
    """
    
    video = db.query(Video).filter(Video.video_id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    comment = db.query(Comment).filter(
        and_(
            Comment.id == comment_id,
            Comment.video_id == video.id
        )
    ).first()
    
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    # Return masked response if needed
    if comment.moderation_status != ModerationStatus.SAFE and not show_original:
        return CommentMaskedResponse(
            id=comment.id,
            comment_id=comment.comment_id,
            author=comment.author,
            published_at=comment.published_at,
            like_count=comment.like_count,
            moderation_status=comment.moderation_status,
            confidence_score=comment.confidence_score,
            risk_score=comment.risk_score,
        )
    
    return CommentResponse.from_orm(comment)


@router.post("/videos/{video_id}/comments/{comment_id}/moderate")
async def moderate_comment(
    video_id: str,
    comment_id: int,
    action: ModeratorActionSchema,
    db: Session = Depends(get_db)
):
    """Allow moderators to change comment status."""
    
    video = db.query(Video).filter(Video.video_id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    comment = db.query(Comment).filter(
        and_(
            Comment.id == comment_id,
            Comment.video_id == video.id
        )
    ).first()
    
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    # Record previous status
    previous_status = comment.moderation_status
    
    # Update status
    comment.moderation_status = action.new_status
    
    # Create moderator action record
    moderator_action = ModeratorAction(
        comment_id=comment.id,
        previous_status=previous_status,
        new_status=action.new_status,
        reason=action.reason,
    )
    
    db.add(moderator_action)
    db.commit()
    
    return {"message": "Comment status updated", "previous_status": previous_status, "new_status": action.new_status}


@router.get("/videos/{video_id}/analytics", response_model=AnalyticsResponse)
async def get_video_analytics(video_id: str, db: Session = Depends(get_db)):
    """Get analytics for a specific video."""
    
    video = db.query(Video).filter(Video.video_id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    analytics = db.query(VideoAnalytics).filter(VideoAnalytics.video_id == video.id).first()
    
    if not analytics:
        # Calculate on the fly if not saved
        total = db.query(func.count(Comment.id)).filter(Comment.video_id == video.id).scalar()
        safe = db.query(func.count(Comment.id)).filter(
            and_(Comment.video_id == video.id, Comment.moderation_status == ModerationStatus.SAFE)
        ).scalar()
        suspected = db.query(func.count(Comment.id)).filter(
            and_(Comment.video_id == video.id, Comment.moderation_status == ModerationStatus.SUSPECTED_PROMOTION)
        ).scalar()
        
        detection_rate = (suspected / total * 100) if total > 0 else 0
        avg_risk = db.query(func.avg(Comment.risk_score)).filter(Comment.video_id == video.id).scalar() or 0
        
        return AnalyticsResponse(
            video_id=video_id,
            total_comments=total or 0,
            safe_comments=safe or 0,
            suspected_comments=suspected or 0,
            blocked_comments=suspected or 0,
            detection_rate=detection_rate,
            average_risk_score=avg_risk or 0.0,
            most_recent_update=video.updated_at,
        )
    
    return AnalyticsResponse(
        video_id=video_id,
        total_comments=analytics.total_comments,
        safe_comments=analytics.safe_comments,
        suspected_comments=analytics.suspected_comments,
        blocked_comments=analytics.blocked_comments,
        detection_rate=analytics.detection_rate,
        average_risk_score=analytics.average_risk_score,
        most_recent_update=video.updated_at,
    )


@router.get("/model-info", response_model=ModelInfoResponse)
async def get_model_info():
    """Get information about the ML model."""
    try:
        model_info = PredictionService.get_model_info()
        return ModelInfoResponse(
            model_name="TF-IDF + LinearSVC",
            input_type="YouTube Comment Text",
            output_type="Comment Classification (SAFE / SUSPECTED_PROMOTION)",
            classes=["SAFE", "SUSPECTED_PROMOTION"],
            description="Binary classification model for detecting online gambling promotion in YouTube comments",
            version="1.0.0",
        )
    except Exception as e:
        logger.error(f"Error getting model info: {str(e)}")
        raise HTTPException(status_code=500, detail="Error loading model information")


@router.get("/analytics/summary")
async def get_summary_analytics(db: Session = Depends(get_db)):
    """Get summary analytics across all analyzed videos."""
    
    total_videos = db.query(func.count(Video.id)).scalar()
    total_comments = db.query(func.count(Comment.id)).scalar()
    safe_comments = db.query(func.count(Comment.id)).filter(
        Comment.moderation_status == ModerationStatus.SAFE
    ).scalar()
    suspected_comments = db.query(func.count(Comment.id)).filter(
        Comment.moderation_status == ModerationStatus.SUSPECTED_PROMOTION
    ).scalar()
    
    detection_rate = (suspected_comments / total_comments * 100) if total_comments > 0 else 0
    avg_risk_score = db.query(func.avg(Comment.risk_score)).scalar() or 0.0
    
    return {
        "total_videos_analyzed": total_videos or 0,
        "total_comments_analyzed": total_comments or 0,
        "safe_comments": safe_comments or 0,
        "suspected_comments": suspected_comments or 0,
        "detection_rate": detection_rate,
        "average_risk_score": avg_risk_score,
    }
