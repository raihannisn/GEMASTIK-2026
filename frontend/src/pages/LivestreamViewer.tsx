import { useState, useEffect, useRef } from 'react';
import { useParams, useLocation } from 'react-router-dom';

interface LiveMessage {
  message_id: string;
  author: string;
  author_thumbnail?: string;
  text: string;
  published_at: string;
  moderation_status: string;
  confidence_score?: number;
  is_hidden: boolean;
}

interface StreamStats {
  total_comments: number;
  safe_comments: number;
  suspected_comments: number;
  blocked_comments: number;
  detection_rate: number;
  messages_per_minute: number;
}

export default function LivestreamViewer() {
  const { video_id } = useParams<{ video_id: string }>();
  const location = useLocation();
  const [messages, setMessages] = useState<LiveMessage[]>([]);
  const [stats, setStats] = useState<StreamStats>({
    total_comments: 0,
    safe_comments: 0,
    suspected_comments: 0,
    blocked_comments: 0,
    detection_rate: 0,
    messages_per_minute: 0,
  });
  const [isConnected, setIsConnected] = useState(false);
  const [isMonitoring, setIsMonitoring] = useState(true);
  const [showFilteredOnly, setShowFilteredOnly] = useState(false);
  const [alerts, setAlerts] = useState<string[]>([]);
  const chatEndRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const [isLoadingMessages, setIsLoadingMessages] = useState(false);

  const sessionId = location.state?.sessionId;
  const streamInfo = location.state?.streamInfo;

  // Load historical messages
  const loadHistoricalMessages = async () => {
    if (!sessionId) return;
    
    setIsLoadingMessages(true);
    try {
      const response = await fetch(
        `http://localhost:8000/api/v1/livestream/session/${sessionId}/messages?limit=100`
      );
      
      if (response.ok) {
        const historicalMessages = await response.json();
        setMessages(historicalMessages);
        console.log(`Loaded ${historicalMessages.length} historical messages`);
      }
    } catch (error) {
      console.error('Error loading historical messages:', error);
    } finally {
      setIsLoadingMessages(false);
    }
  };

  // Auto-scroll to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // WebSocket connection
  useEffect(() => {
    if (!sessionId) return;

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/api/v1/livestream/ws/${sessionId}`;

    const ws = new WebSocket(wsUrl);

    ws.onopen = async () => {
      console.log('WebSocket connected');
      setIsConnected(true);
      
      // Load historical messages when WebSocket connects
      await loadHistoricalMessages();
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        switch (data.type) {
          case 'new_message':
            const newMessage: LiveMessage = data.data;
            setMessages((prev) => [...prev, newMessage]);
            break;

          case 'stats_update':
            setStats(data.data);
            break;

          case 'alert':
            const alert = data.data.message;
            setAlerts((prev) => [alert, ...prev.slice(0, 4)]);
            // Auto-remove alert after 10 seconds
            setTimeout(() => {
              setAlerts((prev) => prev.filter((a) => a !== alert));
            }, 10000);
            break;

          case 'status_change':
            setIsMonitoring(data.status === 'MONITORING');
            break;
        }
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };

    ws.onerror = () => {
      setIsConnected(false);
    };

    ws.onclose = () => {
      setIsConnected(false);
    };

    wsRef.current = ws;

    return () => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.close();
      }
    };
  }, [sessionId]);

  const handlePause = () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ action: 'pause' }));
    }
  };

  const handleResume = () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ action: 'resume' }));
    }
  };

  const displayMessages = showFilteredOnly
    ? messages.filter((m) => m.moderation_status !== 'SAFE')
    : messages;

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'SAFE':
        return 'text-green-400';
      case 'SUSPECTED_PROMOTION':
        return 'text-red-400';
      case 'BLOCKED':
        return 'text-red-600';
      default:
        return 'text-gray-400';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'SAFE':
        return '✅';
      case 'SUSPECTED_PROMOTION':
        return '⚠️';
      case 'BLOCKED':
        return '🚫';
      default:
        return '❓';
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 p-4">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 max-w-7xl mx-auto">
        {/* Main Content - Left & Center */}
        <div className="lg:col-span-2 space-y-4">
          {/* Header */}
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-2xl font-bold text-white flex items-center gap-2">
                  🔴 LIVE {isMonitoring ? '' : '(PAUSED)'}
                  <span className={`inline-block w-3 h-3 rounded-full ${
                    isMonitoring ? 'bg-red-500 animate-pulse' : 'bg-yellow-500'
                  }`}></span>
                </h1>
                <p className="text-slate-300">{streamInfo?.title || 'Loading...'}</p>
                <p className="text-slate-400 text-sm">📺 {streamInfo?.channel}</p>
              </div>
              <div className="text-right">
                <p className={`text-sm ${isConnected ? 'text-green-400' : 'text-red-400'}`}>
                  {isConnected ? '✓ Connected' : '✗ Disconnected'}
                </p>
              </div>
            </div>
          </div>

          {/* YouTube Player */}
          <div className="bg-black rounded-lg overflow-hidden">
            {video_id && (
              <iframe
                width="100%"
                height="400"
                src={`https://www.youtube.com/embed/${video_id}`}
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                allowFullScreen
                title="YouTube Livestream"
              ></iframe>
            )}
          </div>

          {/* Control Buttons */}
          <div className="flex gap-3">
            {isMonitoring ? (
              <button
                onClick={handlePause}
                className="flex-1 bg-yellow-600 hover:bg-yellow-700 text-white font-bold py-2 px-4 rounded transition"
              >
                ⏸ Pause Monitoring
              </button>
            ) : (
              <button
                onClick={handleResume}
                className="flex-1 bg-green-600 hover:bg-green-700 text-white font-bold py-2 px-4 rounded transition"
              >
                ▶ Resume Monitoring
              </button>
            )}
            <button
              onClick={() => setShowFilteredOnly(!showFilteredOnly)}
              className={`flex-1 font-bold py-2 px-4 rounded transition ${
                showFilteredOnly
                  ? 'bg-red-600 hover:bg-red-700 text-white'
                  : 'bg-slate-700 hover:bg-slate-600 text-slate-200'
              }`}
            >
              {showFilteredOnly ? '🔴 Showing Filtered Only' : '⚪ Show All'}
            </button>
          </div>

          {/* Alerts */}
          {alerts.length > 0 && (
            <div className="space-y-2">
              {alerts.map((alert, idx) => (
                <div key={idx} className="bg-red-900/30 border-l-4 border-red-500 p-3 rounded animate-pulse">
                  <p className="text-red-200 font-semibold flex items-center gap-2">
                    <span>⚠️</span>
                    {alert}
                  </p>
                </div>
              ))}
            </div>
          )}

          {/* Live Chat */}
          <div className="bg-slate-800 rounded-lg border border-slate-700 overflow-hidden flex flex-col h-[600px]">
            {/* Chat Header */}
            <div className="bg-slate-700 px-4 py-3 border-b border-slate-600">
              <p className="text-white font-bold">
                💬 LIVE CHAT ({displayMessages.length} messages)
              </p>
            </div>

            {/* Chat Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-3">
              {displayMessages.length === 0 ? (
                <div className="text-center text-slate-400 py-8">
                  <p>Waiting for live chat messages...</p>
                </div>
              ) : (
                displayMessages.map((msg) => (
                  <div
                    key={msg.message_id}
                    className="bg-slate-700 rounded p-3 hover:bg-slate-600 transition"
                  >
                    <div className="flex items-start gap-3">
                      {msg.author_thumbnail && (
                        <img
                          src={msg.author_thumbnail}
                          alt={msg.author}
                          className="w-8 h-8 rounded-full flex-shrink-0"
                        />
                      )}
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-white font-semibold text-sm">@{msg.author}</span>
                          <span className={`text-xs ${getStatusColor(msg.moderation_status)}`}>
                            {getStatusIcon(msg.moderation_status)} {msg.moderation_status.replace(/_/g, ' ')}
                          </span>
                          {msg.confidence_score && (
                            <span className="text-slate-400 text-xs">
                              ({(msg.confidence_score * 100).toFixed(0)}%)
                            </span>
                          )}
                        </div>
                        <p className="text-slate-200 text-sm break-words">
                          {msg.text}
                        </p>
                        <p className="text-slate-500 text-xs mt-1">
                          {new Date(msg.published_at).toLocaleTimeString()}
                        </p>
                      </div>
                    </div>
                  </div>
                ))
              )}
              <div ref={chatEndRef} />
            </div>
          </div>
        </div>

        {/* Sidebar - Stats & Dashboard */}
        <div className="space-y-4">
          {/* Status Card */}
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
            <h3 className="text-white font-bold mb-3">📊 Live Statistics</h3>

            <div className="space-y-3">
              {/* Total Comments */}
              <div className="bg-slate-700 rounded p-3">
                <p className="text-slate-300 text-sm">Total Messages</p>
                <p className="text-3xl font-bold text-white">{stats.total_comments}</p>
              </div>

              {/* Safe Comments */}
              <div className="bg-green-900/30 border border-green-600/30 rounded p-3">
                <p className="text-green-300 text-sm">✅ Safe</p>
                <p className="text-2xl font-bold text-green-300">{stats.safe_comments}</p>
              </div>

              {/* Suspected Comments */}
              <div className="bg-red-900/30 border border-red-600/30 rounded p-3">
                <p className="text-red-300 text-sm">⚠️ Suspected</p>
                <p className="text-2xl font-bold text-red-300">{stats.suspected_comments}</p>
              </div>

              {/* Blocked Comments */}
              <div className="bg-orange-900/30 border border-orange-600/30 rounded p-3">
                <p className="text-orange-300 text-sm">🚫 Blocked</p>
                <p className="text-2xl font-bold text-orange-300">{stats.blocked_comments}</p>
              </div>

              {/* Detection Rate */}
              <div className="bg-blue-900/30 border border-blue-600/30 rounded p-3">
                <p className="text-blue-300 text-sm">Detection Rate</p>
                <p className="text-2xl font-bold text-blue-300">
                  {stats.detection_rate.toFixed(1)}%
                </p>
              </div>

              {/* Messages Per Minute */}
              <div className="bg-purple-900/30 border border-purple-600/30 rounded p-3">
                <p className="text-purple-300 text-sm">Messages/Minute</p>
                <p className="text-2xl font-bold text-purple-300">
                  {stats.messages_per_minute.toFixed(1)}
                </p>
              </div>
            </div>
          </div>

          {/* Info Card */}
          <div className="bg-blue-900/20 border border-blue-500/30 rounded-lg p-4">
            <h3 className="text-blue-300 font-bold mb-3 flex items-center gap-2">
              <span>ℹ️</span> How It Works
            </h3>
            <ul className="text-blue-200 space-y-2 text-xs">
              <li>✓ Real-time YouTube API polling</li>
              <li>✓ ML model classification</li>
              <li>✓ Instant WebSocket updates</li>
              <li>✓ Live statistics tracking</li>
              <li>✓ Automatic alert system</li>
            </ul>
          </div>

          {/* Legend */}
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
            <h3 className="text-white font-bold mb-3">Status Legend</h3>
            <div className="space-y-2 text-sm">
              <div className="flex items-center gap-2">
                <span className="text-green-400">✅</span>
                <span className="text-slate-300">SAFE - Normal message</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-red-400">⚠️</span>
                <span className="text-slate-300">SUSPECTED - Possible promotion</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-red-600">🚫</span>
                <span className="text-slate-300">BLOCKED - Confirmed promotion</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
