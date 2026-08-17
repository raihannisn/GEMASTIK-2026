from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ModerationStatusSchema(str, Enum):
    SAFE = "SAFE"
    SUSPECTED_PROMOTION = "SUSPECTED_PROMOTION"
    BLOCKED = "BLOCKED"


class CommentBase(BaseModel):
    author: str
    text: str
    published_at: datetime
    like_count: int = 0
    reply_count: int = 0


class CommentCreate(CommentBase):
    pass


class CommentResponse(CommentBase):
    id: int
    comment_id: str
    video_id: int
    prediction: ModerationStatusSchema
    moderation_status: ModerationStatusSchema
    confidence_score: Optional[float] = None
    risk_score: Optional[float] = None
    is_flagged: Optional[str] = None
    analyzed_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class CommentMaskedResponse(BaseModel):
    """Response for comments that should be masked."""
    id: int
    comment_id: str
    author: str
    published_at: datetime
    like_count: int
    moderation_status: ModerationStatusSchema
    text: str = "Komentar ini disembunyikan karena terindikasi mengandung promosi judi online."
    is_masked: bool = True
    confidence_score: Optional[float] = None
    risk_score: Optional[float] = None

    class Config:
        from_attributes = True


class VideoBase(BaseModel):
    video_id: str
    title: str
    channel: str
    url: str
    thumbnail: Optional[str] = None


class VideoCreate(VideoBase):
    pass


class VideoResponse(VideoBase):
    id: int
    channel_id: Optional[str] = None
    total_comments: int
    analyzed_at: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class VideoAnalyzeRequest(BaseModel):
    """Request model for analyzing video."""
    url: str = Field(..., description="YouTube video URL or video ID")
    max_comments: int = Field(100, description="Maximum comments to analyze (default: 100, max: 10000)")


class VideoAnalyzeResponse(BaseModel):
    """Response model for video analysis."""
    video_id: str
    title: str
    channel: str
    total_comments_analyzed: int
    safe_comments: int
    suspected_comments: int
    blocked_comments: int
    detection_rate: float
    average_risk_score: float
    analyzed_at: datetime


class PredictionRequest(BaseModel):
    """Request model for prediction."""
    text: str = Field(..., description="Comment text to predict")


class PredictionResponse(BaseModel):
    """Response model for prediction."""
    text: str
    prediction: ModerationStatusSchema
    confidence_score: Optional[float] = None
    risk_score: Optional[float] = None
    is_promotion: bool


class ModeratorAction(BaseModel):
    """Moderator action model."""
    comment_id: int
    new_status: ModerationStatusSchema
    reason: Optional[str] = None


class AnalyticsResponse(BaseModel):
    """Analytics response model."""
    video_id: str
    total_comments: int
    safe_comments: int
    suspected_comments: int
    blocked_comments: int
    detection_rate: float
    average_risk_score: float
    most_recent_update: datetime


class ModelInfoResponse(BaseModel):
    """Model information response."""
    model_name: str = Field("TF-IDF + LinearSVC", alias="model_name")
    input_type: str = "YouTube Comment Text"
    output_type: str = "Comment Classification"
    classes: List[str] = ["SAFE", "SUSPECTED_PROMOTION"]
    accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    description: str = "Binary classification model for detecting online gambling promotion in YouTube comments"
    version: str = "1.0.0"

    class Config:
        populate_by_name = True
