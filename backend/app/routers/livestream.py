import logging
import json
import uuid
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, WebSocket, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from pydantic import BaseModel
from app.models.database import get_db, SessionLocal
from app.models.models import LivestreamSession, LiveChatMessage, LiveModerationEvent, ModerationStatus
from app.services.youtube_live_service import get_youtube_live_service
from app.websocket.live_chat import manager

router = APIRouter(prefix="/api/v1/livestream", tags=["livestream"])

logger = logging.getLogger(__name__)


# Pydantic Models
class LivestreamStartRequest(BaseModel):
    """Request to start livestream monitoring."""
    youtube_url: str


class LivestreamStartResponse(BaseModel):
    """Response after starting livestream monitoring."""
    session_id: str
    video_id: str
    title: str
    channel: str
    thumbnail: Optional[str]
    url: str
    is_live: bool
    status: str


class LivestreamStatusResponse(BaseModel):
    """Livestream status response."""
    session_id: str
    video_id: str
    title: str
    channel: str
    is_live: bool
    monitoring_status: str
    total_comments: int
    safe_comments: int
    suspected_comments: int
    blocked_comments: int
    detection_rate: float
    messages_per_minute: float


class LiveChatMessageResponse(BaseModel):
    """Live chat message response."""
    message_id: str
    author: str
    author_thumbnail: Optional[str]
    text: str
    published_at: str
    moderation_status: str
    confidence_score: Optional[float]
    is_hidden: bool

    class Config:
        from_attributes = True


class LivestreamAnalyticsResponse(BaseModel):
    """Livestream analytics response."""
    session_id: str
    total_comments: int
    safe_comments: int
    suspected_comments: int
    blocked_comments: int
    detection_rate: float
    messages_per_minute: float
    started_at: str
    duration_seconds: int


class LivestreamReportResponse(BaseModel):
    """Livestream moderation report."""
    session_id: str
    title: str
    channel: str
    duration_seconds: int
    total_comments: int
    safe_comments: int
    suspected_comments: int
    blocked_comments: int
    detection_rate: float
    peak_messages_per_minute: float
    monitoring_started_at: str
    monitoring_ended_at: Optional[str]


# API Endpoints

@router.post("/start", response_model=LivestreamStartResponse)
async def start_livestream_monitoring(
    request: LivestreamStartRequest,
    db: Session = Depends(get_db)
):
    """
    Start monitoring a YouTube livestream.
    
    Validates the livestream and initializes real-time monitoring.
    """
    youtube_service = get_youtube_live_service()
    
    # Extract video ID from URL
    video_id = youtube_service.extract_video_id(request.youtube_url)
    if not video_id:
        raise HTTPException(status_code=400, detail="Invalid YouTube URL")
    
    # Validate livestream
    is_live, stream_info = await youtube_service.validate_livestream(video_id)
    if not is_live or not stream_info:
        raise HTTPException(
            status_code=400,
            detail=stream_info.get('error', 'Video is not currently live')
        )
    
    # Check if already monitoring
    existing = db.query(LivestreamSession).filter(
        LivestreamSession.video_id == video_id
    ).first()
    
    if existing and existing.monitoring_status == "MONITORING":
        raise HTTPException(
            status_code=400,
            detail="Already monitoring this livestream"
        )
    
    # Create session
    session_id = str(uuid.uuid4())
    # Parse start time, handling YouTube's Z timezone format
    start_time_str = stream_info.get('start_time', datetime.utcnow().isoformat())
    if start_time_str and start_time_str.endswith('Z'):
        start_time_str = start_time_str[:-1] + '+00:00'
    session = LivestreamSession(
        video_id=video_id,
        session_id=session_id,
        title=stream_info.get('title', 'Unknown'),
        channel=stream_info.get('channel', 'Unknown'),
        channel_id=stream_info.get('channel_id'),
        thumbnail=stream_info.get('thumbnail'),
        url=stream_info.get('url'),
        live_chat_id=stream_info.get('live_chat_id'),
        is_live="ACTIVE",
        monitoring_status="MONITORING",
        started_at=datetime.fromisoformat(start_time_str),
    )
    
    db.add(session)
    db.commit()
    db.refresh(session)
    
    # Start monitoring
    await manager.start_monitoring(session_id, stream_info.get('live_chat_id'))
    
    logger.info(f"Started monitoring livestream: {video_id} (session: {session_id})")
    
    return LivestreamStartResponse(
        session_id=session_id,
        video_id=video_id,
        title=session.title,
        channel=session.channel,
        thumbnail=session.thumbnail,
        url=session.url,
        is_live=True,
        status="MONITORING"
    )


@router.get("/{video_id}/status", response_model=LivestreamStatusResponse)
async def get_livestream_status(
    video_id: str,
    db: Session = Depends(get_db)
):
    """Get current status of a livestream monitoring session."""
    session = db.query(LivestreamSession).filter(
        LivestreamSession.video_id == video_id
    ).order_by(desc(LivestreamSession.created_at)).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Livestream session not found")
    
    return LivestreamStatusResponse(
        session_id=session.session_id,
        video_id=video_id,
        title=session.title,
        channel=session.channel,
        is_live=session.is_live == "ACTIVE",
        monitoring_status=session.monitoring_status,
        total_comments=session.total_comments,
        safe_comments=session.safe_comments,
        suspected_comments=session.suspected_comments,
        blocked_comments=session.blocked_comments,
        detection_rate=session.detection_rate,
        messages_per_minute=session.messages_per_minute
    )


@router.get("/{video_id}/comments", response_model=List[LiveChatMessageResponse])
async def get_livestream_comments(
    video_id: str,
    limit: int = Query(50, ge=1, le=500),
    skip: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get live chat messages for a livestream."""
    session = db.query(LivestreamSession).filter(
        LivestreamSession.video_id == video_id
    ).order_by(desc(LivestreamSession.created_at)).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Livestream session not found")
    
    messages = db.query(LiveChatMessage).filter(
        LiveChatMessage.session_id == session.id
    ).order_by(desc(LiveChatMessage.created_at)).offset(skip).limit(limit).all()
    
    # Reverse to show chronological order
    messages.reverse()
    
    return [
        LiveChatMessageResponse(
            message_id=m.message_id,
            author=m.author,
            author_thumbnail=m.author_thumbnail,
            text=m.text if m.moderation_status == ModerationStatus.SAFE else "[COMMENT FILTERED]",
            published_at=m.published_at.isoformat() if m.published_at else "",
            moderation_status=m.moderation_status.value,
            confidence_score=m.confidence_score,
            is_hidden=m.is_hidden or False
        )
        for m in messages
    ]


@router.get("/session/{session_id}/messages", response_model=List[LiveChatMessageResponse])
async def get_session_messages(
    session_id: str,
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get live chat messages for a livestream session by session_id."""
    session = db.query(LivestreamSession).filter(
        LivestreamSession.session_id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Livestream session not found")
    
    messages = db.query(LiveChatMessage).filter(
        LiveChatMessage.session_id == session.id
    ).order_by(LiveChatMessage.created_at.asc()).offset(skip).limit(limit).all()
    
    return [
        LiveChatMessageResponse(
            message_id=m.message_id,
            author=m.author,
            author_thumbnail=m.author_thumbnail,
            text=m.text if m.moderation_status == ModerationStatus.SAFE else "[COMMENT FILTERED]",
            published_at=m.published_at.isoformat() if m.published_at else "",
            moderation_status=m.moderation_status.value,
            confidence_score=m.confidence_score,
            is_hidden=m.is_hidden or False
        )
        for m in messages
    ]


@router.post("/{video_id}/stop")
async def stop_livestream_monitoring(
    video_id: str,
    db: Session = Depends(get_db)
):
    """Stop monitoring a livestream."""
    session = db.query(LivestreamSession).filter(
        LivestreamSession.video_id == video_id
    ).order_by(desc(LivestreamSession.created_at)).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Livestream session not found")
    
    # Stop monitoring
    await manager.stop_monitoring(session.session_id)
    
    # Update session
    session.monitoring_status = "STOPPED"
    session.monitoring_ended_at = datetime.utcnow()
    db.commit()
    
    logger.info(f"Stopped monitoring livestream: {video_id}")
    
    return {"status": "stopped", "session_id": session.session_id}


@router.get("/{video_id}/analytics", response_model=LivestreamAnalyticsResponse)
async def get_livestream_analytics(
    video_id: str,
    db: Session = Depends(get_db)
):
    """Get analytics for a livestream."""
    session = db.query(LivestreamSession).filter(
        LivestreamSession.video_id == video_id
    ).order_by(desc(LivestreamSession.created_at)).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Livestream session not found")
    
    # Calculate duration
    end_time = session.monitoring_ended_at or datetime.utcnow()
    duration = (end_time - session.monitoring_started_at).total_seconds()
    
    return LivestreamAnalyticsResponse(
        session_id=session.session_id,
        total_comments=session.total_comments,
        safe_comments=session.safe_comments,
        suspected_comments=session.suspected_comments,
        blocked_comments=session.blocked_comments,
        detection_rate=session.detection_rate,
        messages_per_minute=session.messages_per_minute,
        started_at=session.monitoring_started_at.isoformat(),
        duration_seconds=int(duration)
    )


@router.get("/{video_id}/report", response_model=LivestreamReportResponse)
async def get_livestream_report(
    video_id: str,
    db: Session = Depends(get_db)
):
    """Get moderation report for a livestream."""
    session = db.query(LivestreamSession).filter(
        LivestreamSession.video_id == video_id
    ).order_by(desc(LivestreamSession.created_at)).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Livestream session not found")
    
    # Calculate duration
    end_time = session.monitoring_ended_at or datetime.utcnow()
    duration = (end_time - session.monitoring_started_at).total_seconds()
    
    return LivestreamReportResponse(
        session_id=session.session_id,
        title=session.title,
        channel=session.channel,
        duration_seconds=int(duration),
        total_comments=session.total_comments,
        safe_comments=session.safe_comments,
        suspected_comments=session.suspected_comments,
        blocked_comments=session.blocked_comments,
        detection_rate=session.detection_rate,
        peak_messages_per_minute=session.messages_per_minute,
        monitoring_started_at=session.monitoring_started_at.isoformat(),
        monitoring_ended_at=session.monitoring_ended_at.isoformat() if session.monitoring_ended_at else None
    )


@router.websocket("/ws/{session_id}")
async def websocket_livestream(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time livestream monitoring.
    
    Clients connect here to receive real-time updates about:
    - New live chat messages
    - Moderation alerts
    - Statistics updates
    - Detection notifications
    """
    logger.info(f"WebSocket connection attempt for session {session_id}")
    
    # Create database session (not using dependency injection for WebSocket)
    db = SessionLocal()
    
    try:
        # Verify session exists
        session = db.query(LivestreamSession).filter(
            LivestreamSession.session_id == session_id
        ).first()
        
        if not session:
            logger.error(f"Session {session_id} not found, closing WebSocket")
            await websocket.close(code=4004, reason="Session not found")
            return
        
        logger.info(f"Session {session_id} found, accepting WebSocket connection")
        await manager.connect(session_id, websocket)
        
        try:
            while True:
                # Keep connection alive and listen for client messages
                data = await websocket.receive_text()
                
                # Handle client commands (pause, resume, etc.)
                try:
                    message = json.loads(data)
                    
                    if message.get('action') == 'pause':
                        session.monitoring_status = "PAUSED"
                        db.commit()
                        await manager.broadcast(session_id, {
                            'type': 'status_change',
                            'status': 'PAUSED'
                        })
                    
                    elif message.get('action') == 'resume':
                        session.monitoring_status = "MONITORING"
                        db.commit()
                        await manager.broadcast(session_id, {
                            'type': 'status_change',
                            'status': 'MONITORING'
                        })
                    
                except json.JSONDecodeError as e:
                    logger.warning(f"Error parsing client message: {str(e)}")
        
        except Exception as e:
            logger.error(f"WebSocket error: {str(e)}")
        
        finally:
            await manager.disconnect(session_id, websocket)
            logger.info(f"WebSocket disconnected for session {session_id}")
    
    finally:
        db.close()
