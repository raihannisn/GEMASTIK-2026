import logging
import json
import asyncio
from typing import Set, Dict, List
from datetime import datetime
from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from app.models.models import LivestreamSession, LiveChatMessage, LiveModerationEvent, ModerationStatus
from app.services.prediction_service import PredictionService
from app.services.youtube_live_service import get_youtube_live_service
from app.models.database import SessionLocal

logger = logging.getLogger(__name__)


class LiveChatConnectionManager:
    """Manages WebSocket connections for live chat monitoring."""
    
    def __init__(self):
        # active_connections[session_id] = list of websockets
        self.active_connections: Dict[str, List[WebSocket]] = {}
        # monitoring_tasks[session_id] = asyncio task
        self.monitoring_tasks: Dict[str, asyncio.Task] = {}
        # polling_state[session_id] = {live_chat_id, next_page_token, polling_interval}
        self.polling_state: Dict[str, Dict] = {}
    
    async def connect(self, session_id: str, websocket: WebSocket):
        """Accept a new WebSocket connection."""
        await websocket.accept()
        if session_id not in self.active_connections:
            self.active_connections[session_id] = []
        self.active_connections[session_id].append(websocket)
        logger.info(f"Client connected to livestream {session_id}")
    
    async def disconnect(self, session_id: str, websocket: WebSocket):
        """Remove a WebSocket connection."""
        if session_id in self.active_connections:
            self.active_connections[session_id].remove(websocket)
            if not self.active_connections[session_id]:
                del self.active_connections[session_id]
                logger.info(f"No more connections for livestream {session_id}")
    
    async def broadcast(self, session_id: str, message: Dict):
        """Broadcast message to all clients connected to a session."""
        if session_id not in self.active_connections:
            logger.debug(f"No active WebSocket connections for session {session_id}")
            return
        
        num_connections = len(self.active_connections[session_id])
        logger.debug(f"Broadcasting to {num_connections} connections for session {session_id}: {message.get('type', 'unknown')}")
        
        for connection in self.active_connections[session_id]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to connection: {str(e)}")
    
    async def start_monitoring(self, session_id: str, live_chat_id: str):
        """Start monitoring live chat for a session."""
        if session_id in self.monitoring_tasks:
            logger.warning(f"Monitoring already running for {session_id}")
            return
        
        # Initialize polling state
        self.polling_state[session_id] = {
            'live_chat_id': live_chat_id,
            'next_page_token': None,
            'polling_interval': 2000,
            'is_running': True,
        }
        
        # Create monitoring task
        task = asyncio.create_task(self._monitor_live_chat(session_id))
        self.monitoring_tasks[session_id] = task
        logger.info(f"Started monitoring livestream {session_id}")
    
    async def stop_monitoring(self, session_id: str):
        """Stop monitoring live chat for a session."""
        if session_id in self.polling_state:
            self.polling_state[session_id]['is_running'] = False
        
        if session_id in self.monitoring_tasks:
            task = self.monitoring_tasks[session_id]
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
            del self.monitoring_tasks[session_id]
        
        logger.info(f"Stopped monitoring livestream {session_id}")
    
    async def _monitor_live_chat(self, session_id: str):
        """Monitor live chat messages (runs in background)."""
        youtube_service = get_youtube_live_service()
        db = SessionLocal()
        
        try:
            while self.polling_state[session_id]['is_running']:
                try:
                    state = self.polling_state[session_id]
                    live_chat_id = state['live_chat_id']
                    page_token = state.get('next_page_token')
                    
                    # Fetch new messages
                    messages, next_token, polling_interval = await youtube_service.get_live_chat_messages(
                        live_chat_id,
                        page_token
                    )
                    
                    if messages is None:
                        # API error, wait and retry
                        await asyncio.sleep(5)
                        continue
                    
                    # Update polling state
                    state['next_page_token'] = next_token
                    if polling_interval:
                        state['polling_interval'] = polling_interval / 1000  # Convert to seconds
                    
                    # Process each message
                    for msg_data in messages:
                        await self._process_message(session_id, msg_data, db)
                    
                    # Get session to update stats
                    session = db.query(LivestreamSession).filter(
                        LivestreamSession.session_id == session_id
                    ).first()
                    
                    if session:
                        # Broadcast stats update
                        await self.broadcast(session_id, {
                            'type': 'stats_update',
                            'data': {
                                'total_comments': session.total_comments,
                                'safe_comments': session.safe_comments,
                                'suspected_comments': session.suspected_comments,
                                'blocked_comments': session.blocked_comments,
                                'detection_rate': session.detection_rate,
                                'messages_per_minute': session.messages_per_minute,
                            }
                        })
                    
                    # Wait before next poll
                    await asyncio.sleep(state['polling_interval'])
                    
                except asyncio.CancelledError:
                    break
                except Exception as e:
                    logger.error(f"Error in live chat monitoring: {str(e)}")
                    # Rollback database session on error to recover from transaction rollback
                    try:
                        db.rollback()
                    except Exception as rollback_error:
                        logger.error(f"Error rolling back database session: {str(rollback_error)}")
                    await asyncio.sleep(5)  # Wait before retry
        
        finally:
            db.close()
            logger.info(f"Monitoring task ended for {session_id}")
    
    async def _process_message(self, session_id: str, msg_data: Dict, db: Session):
        """Process a single live chat message."""
        try:
            # Get session
            session = db.query(LivestreamSession).filter(
                LivestreamSession.session_id == session_id
            ).first()
            
            if not session:
                logger.warning(f"Session {session_id} not found")
                return
            
            # Check if message already exists (to avoid duplicates)
            existing_message = db.query(LiveChatMessage).filter(
                LiveChatMessage.message_id == msg_data.get('message_id')
            ).first()
            
            if existing_message:
                logger.debug(f"Message {msg_data.get('message_id')} already exists, skipping")
                return
            
            # Make prediction
            text = msg_data.get('text', '')
            prediction_label, confidence_score = PredictionService.predict(text)
            
            # Determine moderation status
            moderation_status = ModerationStatus.SAFE
            if prediction_label == "SUSPECTED_PROMOTION":
                moderation_status = ModerationStatus.SUSPECTED_PROMOTION
            
            # Parse published_at to datetime if it's a string
            published_at = msg_data.get('published_at')
            if isinstance(published_at, str):
                try:
                    # Handle YouTube's ISO format with Z timezone
                    if published_at.endswith('Z'):
                        published_at = published_at[:-1] + '+00:00'
                    published_at = datetime.fromisoformat(published_at)
                except:
                    logger.warning(f"Could not parse published_at: {published_at}")
                    published_at = datetime.utcnow()
            
            # Create message record
            message = LiveChatMessage(
                session_id=session.id,
                message_id=msg_data.get('message_id'),
                author=msg_data.get('author'),
                author_id=msg_data.get('author_id'),
                author_thumbnail=msg_data.get('author_thumbnail'),
                text=text,
                original_text=text,
                published_at=published_at,
                prediction=moderation_status,
                moderation_status=moderation_status,
                confidence_score=confidence_score,
                is_hidden=moderation_status != ModerationStatus.SAFE,
            )
            
            db.add(message)
            db.commit()
            
            logger.info(f"Saved message {msg_data.get('message_id')} from {msg_data.get('author')}: {text[:50]}")
            
            # Update session stats
            session.total_comments += 1
            if moderation_status == ModerationStatus.SAFE:
                session.safe_comments += 1
            elif moderation_status == ModerationStatus.SUSPECTED_PROMOTION:
                session.suspected_comments += 1
            elif moderation_status == ModerationStatus.BLOCKED:
                session.blocked_comments += 1
            
            # Calculate detection rate
            if session.total_comments > 0:
                detected = session.suspected_comments + session.blocked_comments
                session.detection_rate = (detected / session.total_comments) * 100
            
            db.commit()
            
            # Check for promotion spike
            if moderation_status == ModerationStatus.SUSPECTED_PROMOTION:
                await self._check_promotion_spike(session_id, session, db)
            
            # Broadcast message to clients
            logger.info(f"Broadcasting message to session {session_id}")
            await self.broadcast(session_id, {
                'type': 'new_message',
                'data': {
                    'message_id': message.message_id,
                    'author': message.author,
                    'author_thumbnail': message.author_thumbnail,
                    'text': message.text if moderation_status == ModerationStatus.SAFE else '[FILTERED]',
                    'published_at': message.published_at.isoformat() if message.published_at else "",
                    'moderation_status': moderation_status.value,
                    'confidence_score': confidence_score,
                    'is_hidden': message.is_hidden,
                }
            })
        
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}", exc_info=True)
            # Rollback on error to clear any partial transaction
            try:
                db.rollback()
            except Exception as rollback_error:
                logger.error(f"Error rolling back on message processing error: {str(rollback_error)}")

    
    async def _check_promotion_spike(self, session_id: str, session: LivestreamSession, db: Session):
        """Check if there's a spike in promotion comments."""
        # Get recent message count (last 1 minute)
        from sqlalchemy import func, and_
        from datetime import timedelta
        
        one_minute_ago = datetime.utcnow() - timedelta(minutes=1)
        
        recent_suspected = db.query(func.count(LiveChatMessage.id)).filter(
            and_(
                LiveChatMessage.session_id == session.id,
                LiveChatMessage.moderation_status == ModerationStatus.SUSPECTED_PROMOTION,
                LiveChatMessage.created_at >= one_minute_ago
            )
        ).scalar() or 0
        
        # Threshold: 10 messages per minute
        if recent_suspected >= 10:
            # Create alert event
            event = LiveModerationEvent(
                session_id=session.id,
                event_type='ALERT',
                detection_type='PROMOTION_SPIKE',
                threshold_value=10,
                current_value=recent_suspected,
                description=f'Unusual spike detected: {recent_suspected} suspected comments in last minute'
            )
            db.add(event)
            db.commit()
            
            # Broadcast alert
            await self.broadcast(session_id, {
                'type': 'alert',
                'data': {
                    'alert_type': 'PROMOTION_SPIKE',
                    'message': f'An unusual increase in suspected gambling promotion comments has been detected. ({recent_suspected} messages/min)',
                    'current_value': recent_suspected,
                    'threshold_value': 10,
                }
            })


# Global manager
manager = LiveChatConnectionManager()
