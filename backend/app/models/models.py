from sqlalchemy import Column, String, DateTime, Integer, Float, Text, ForeignKey, Enum, func
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.models.database import Base


class ModerationStatus(str, enum.Enum):
    """Enumeration for moderation status."""
    SAFE = "SAFE"
    SUSPECTED_PROMOTION = "SUSPECTED_PROMOTION"
    BLOCKED = "BLOCKED"


class Video(Base):
    """Video model for storing YouTube video information."""
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(String(255), unique=True, index=True, nullable=False)
    title = Column(String(500), nullable=False)
    channel = Column(String(255), nullable=False)
    channel_id = Column(String(255), nullable=True)
    thumbnail = Column(String(500), nullable=True)
    url = Column(String(500), nullable=False)
    total_comments = Column(Integer, default=0)
    analyzed_at = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    comments = relationship("Comment", back_populates="video", cascade="all, delete-orphan")
    analytics = relationship("VideoAnalytics", back_populates="video", cascade="all, delete-orphan")

    class Config:
        orm_mode = True


class Comment(Base):
    """Comment model for storing YouTube comments."""
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    comment_id = Column(String(255), unique=True, index=True, nullable=False)
    video_id = Column(Integer, ForeignKey("videos.id"), index=True, nullable=False)
    author = Column(String(255), nullable=False)
    author_id = Column(String(255), nullable=True)
    text = Column(Text, nullable=False)
    original_text = Column(Text, nullable=True)  # Store original for review
    published_at = Column(DateTime, nullable=False)
    like_count = Column(Integer, default=0)
    reply_count = Column(Integer, default=0)
    
    # Prediction results
    prediction = Column(Enum(ModerationStatus), default=ModerationStatus.SAFE, index=True)
    moderation_status = Column(Enum(ModerationStatus), default=ModerationStatus.SAFE, index=True)
    confidence_score = Column(Float, nullable=True)  # Model decision score
    risk_score = Column(Float, nullable=True)  # 0.0 to 1.0
    
    # Metadata
    is_flagged = Column(String(50), default=False, nullable=True)  # false_positive, false_negative, etc
    flag_reason = Column(Text, nullable=True)
    analyzed_at = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    video = relationship("Video", back_populates="comments")
    moderator_actions = relationship("ModeratorAction", back_populates="comment", cascade="all, delete-orphan")

    class Config:
        orm_mode = True


class ModeratorAction(Base):
    """Moderator action model for tracking moderation history."""
    __tablename__ = "moderator_actions"

    id = Column(Integer, primary_key=True, index=True)
    comment_id = Column(Integer, ForeignKey("comments.id"), index=True, nullable=False)
    previous_status = Column(Enum(ModerationStatus), nullable=True)
    new_status = Column(Enum(ModerationStatus), nullable=False)
    reason = Column(Text, nullable=True)
    moderator_id = Column(String(255), nullable=True)  # For future admin tracking
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    comment = relationship("Comment", back_populates="moderator_actions")

    class Config:
        orm_mode = True


class VideoAnalytics(Base):
    """Video analytics model for storing aggregated statistics."""
    __tablename__ = "video_analytics"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), index=True, nullable=False)
    total_comments = Column(Integer, default=0)
    safe_comments = Column(Integer, default=0)
    suspected_comments = Column(Integer, default=0)
    blocked_comments = Column(Integer, default=0)
    detection_rate = Column(Float, default=0.0)
    average_risk_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    video = relationship("Video", back_populates="analytics")

    class Config:
        orm_mode = True


class LivestreamSession(Base):
    """Livestream session model for real-time monitoring."""
    __tablename__ = "livestream_sessions"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(String(255), unique=True, index=True, nullable=False)
    session_id = Column(String(255), unique=True, index=True, nullable=False)
    
    # Stream info
    title = Column(String(500), nullable=False)
    channel = Column(String(255), nullable=False)
    channel_id = Column(String(255), nullable=True)
    thumbnail = Column(String(500), nullable=True)
    url = Column(String(500), nullable=False)
    
    # Live chat info
    live_chat_id = Column(String(255), nullable=True)
    
    # Status
    is_live = Column(String(50), default="ACTIVE", index=True)  # ACTIVE, ENDED, ERROR
    monitoring_status = Column(String(50), default="MONITORING")  # MONITORING, PAUSED, STOPPED
    
    # Statistics
    total_comments = Column(Integer, default=0)
    safe_comments = Column(Integer, default=0)
    suspected_comments = Column(Integer, default=0)
    blocked_comments = Column(Integer, default=0)
    detection_rate = Column(Float, default=0.0)
    messages_per_minute = Column(Float, default=0.0)
    
    # Timestamps
    started_at = Column(DateTime, nullable=False)
    monitoring_started_at = Column(DateTime, default=datetime.utcnow)
    monitoring_ended_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    live_chat_messages = relationship("LiveChatMessage", back_populates="session", cascade="all, delete-orphan")
    moderation_events = relationship("LiveModerationEvent", back_populates="session", cascade="all, delete-orphan")

    class Config:
        orm_mode = True


class LiveChatMessage(Base):
    """Live chat message model for storing real-time comments."""
    __tablename__ = "live_chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("livestream_sessions.id"), index=True, nullable=False)
    message_id = Column(String(255), unique=True, index=True, nullable=False)
    
    # Author info
    author = Column(String(255), nullable=False)
    author_id = Column(String(255), nullable=True)
    author_thumbnail = Column(String(500), nullable=True)
    
    # Content
    text = Column(Text, nullable=False)
    original_text = Column(Text, nullable=True)  # Original for review
    
    # Timestamps
    published_at = Column(DateTime, nullable=False)
    received_at = Column(DateTime, default=datetime.utcnow)
    
    # Prediction
    prediction = Column(Enum(ModerationStatus), default=ModerationStatus.SAFE, index=True)
    moderation_status = Column(Enum(ModerationStatus), default=ModerationStatus.SAFE, index=True)
    confidence_score = Column(Float, nullable=True)  # Model decision score
    risk_score = Column(Float, nullable=True)  # 0.0 to 1.0
    
    # Moderation
    moderator_decision = Column(Enum(ModerationStatus), nullable=True)
    moderator_id = Column(String(255), nullable=True)
    moderator_notes = Column(Text, nullable=True)
    
    # Metadata
    is_hidden = Column(String(50), default=False, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    session = relationship("LivestreamSession", back_populates="live_chat_messages")

    class Config:
        orm_mode = True


class LiveModerationEvent(Base):
    """Live moderation event model for tracking real-time moderation actions."""
    __tablename__ = "live_moderation_events"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("livestream_sessions.id"), index=True, nullable=False)
    
    # Event type
    event_type = Column(String(50), nullable=False)  # DETECTION, ALERT, ACTION, etc
    
    # Detection info
    detection_type = Column(String(50), nullable=True)  # PROMOTION_SPIKE, NEW_DETECTION, etc
    message_id = Column(String(255), nullable=True)
    
    # Threshold
    threshold_value = Column(Integer, nullable=True)
    current_value = Column(Integer, nullable=True)
    
    # Description
    description = Column(Text, nullable=True)
    
    # Moderator action
    moderator_action = Column(String(255), nullable=True)
    moderator_id = Column(String(255), nullable=True)
    
    # Timestamps
    triggered_at = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    session = relationship("LivestreamSession", back_populates="moderation_events")

    class Config:
        orm_mode = True
