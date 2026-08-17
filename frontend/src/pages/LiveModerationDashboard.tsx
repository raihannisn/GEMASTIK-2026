import { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts';

interface ModerationSession {
  session_id: string;
  video_id: string;
  title: string;
  channel: string;
  is_live: boolean;
  monitoring_status: string;
  total_comments: number;
  safe_comments: number;
  suspected_comments: number;
  blocked_comments: number;
  detection_rate: number;
  messages_per_minute: number;
}

export default function LiveModerationDashboard() {
  const [sessions, setSessions] = useState<ModerationSession[]>([]);
  const [selectedSession, setSelectedSession] = useState<ModerationSession | null>(null);
  const [chartData, setChartData] = useState<any[]>([]);
  const [detectionThreshold, setDetectionThreshold] = useState(10);

  // Fetch sessions on mount
  useEffect(() => {
    // In a real app, you would fetch active sessions from the API
    // For now, we'll show demo data
    const demoSessions: ModerationSession[] = [
      {
        session_id: 'session-1',
        video_id: 'dQw4w9WgXcQ',
        title: 'Gaming Livestream',
        channel: 'Demo',
        is_live: true,
        monitoring_status: 'MONITORING',
        total_comments: 1245,
        safe_comments: 1158,
        suspected_comments: 87,
        blocked_comments: 0,
        detection_rate: 6.99,
        messages_per_minute: 42,
      },
    ];
    setSessions(demoSessions);
    setSelectedSession(demoSessions[0]);
    generateChartData();
  }, []);

  const generateChartData = () => {
    // Generate demo chart data
    const data = [];
    for (let i = 0; i < 60; i += 5) {
      data.push({
        time: `${14 + Math.floor(i / 60)}:${String(i % 60).padStart(2, '0')}`,
        safe: Math.floor(Math.random() * 30) + 10,
        suspected: Math.floor(Math.random() * 15) + 2,
        blocked: Math.floor(Math.random() * 5),
      });
    }
    setChartData(data);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-white mb-2 flex items-center gap-3">
            LIVE MODERATION DASHBOARD
          </h1>
          <p className="text-slate-300">Real-time monitoring and moderation control panel</p>
        </div>

        {/* Active Sessions */}
        {sessions.length > 0 && (
          <div className="mb-8">
            <h2 className="text-2xl font-bold text-white mb-4">Active Livestreams</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {sessions.map((session) => (
                <div
                  key={session.session_id}
                  onClick={() => setSelectedSession(session)}
                  className={`bg-slate-800 rounded-lg p-6 border-2 cursor-pointer transition ${
                    selectedSession?.session_id === session.session_id
                      ? 'border-red-500 shadow-lg shadow-red-500/20'
                      : 'border-slate-700 hover:border-slate-600'
                  }`}
                >
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <h3 className="text-white font-bold text-lg">{session.title}</h3>
                      <p className="text-slate-400 text-sm"> {session.channel}</p>
                    </div>
                    <span className="flex items-center gap-2 text-red-400">
                      <span className="inline-block w-3 h-3 rounded-full bg-red-500 animate-pulse"></span>
                      LIVE
                    </span>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <p className="text-slate-400 text-xs">Total Messages</p>
                      <p className="text-2xl font-bold text-white">{session.total_comments}</p>
                    </div>
                    <div>
                      <p className="text-slate-400 text-xs">Detection Rate</p>
                      <p className="text-2xl font-bold text-red-400">{session.detection_rate.toFixed(1)}%</p>
                    </div>
                    <div>
                      <p className="text-slate-400 text-xs">Suspected</p>
                      <p className="text-xl font-bold text-red-300">{session.suspected_comments}</p>
                    </div>
                    <div>
                      <p className="text-slate-400 text-xs">Messages/Min</p>
                      <p className="text-xl font-bold text-yellow-300">{session.messages_per_minute}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {selectedSession && (
          <>
            {/* Control Panel */}
            <div className="mb-8 bg-slate-800 rounded-lg p-6 border border-slate-700">
              <h2 className="text-2xl font-bold text-white mb-4">Moderator Controls</h2>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
                {/* Status */}
                <div className="bg-slate-700 rounded p-4">
                  <p className="text-slate-300 text-sm mb-2">Monitoring Status</p>
                  <p className="text-xl font-bold text-white">
                    {selectedSession.monitoring_status === 'MONITORING' ? '▶ MONITORING' : '⏸ PAUSED'}
                  </p>
                </div>

                {/* Session ID */}
                <div className="bg-slate-700 rounded p-4">
                  <p className="text-slate-300 text-sm mb-2">Session ID</p>
                  <p className="text-sm font-mono text-slate-300 truncate">{selectedSession.session_id}</p>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex gap-3 flex-wrap">
                <button className="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-6 rounded transition">
                  ⏸ Pause Monitoring
                </button>
                <button className="bg-green-600 hover:bg-green-700 text-white font-bold py-2 px-6 rounded transition">
                  ▶ Resume Monitoring
                </button>
                <button className="bg-red-600 hover:bg-red-700 text-white font-bold py-2 px-6 rounded transition">
                  Clear Chat
                </button>
                <button className="bg-purple-600 hover:bg-purple-700 text-white font-bold py-2 px-6 rounded transition">
                  Export Report
                </button>
              </div>
            </div>

            {/* Threshold Settings */}
            <div className="mb-8 bg-slate-800 rounded-lg p-6 border border-slate-700">
              <h2 className="text-2xl font-bold text-white mb-4">⚠️ Alert Settings</h2>

              <div className="bg-slate-700 rounded p-4">
                <label className="text-white font-semibold mb-3 block">
                  Detection Threshold (comments per minute)
                </label>
                <div className="flex items-center gap-4">
                  <input
                    type="range"
                    min="1"
                    max="50"
                    value={detectionThreshold}
                    onChange={(e) => setDetectionThreshold(Number(e.target.value))}
                    className="flex-1"
                  />
                  <div className="text-white font-bold min-w-fit">
                    <span className="text-2xl">{detectionThreshold}</span> messages/min
                  </div>
                </div>
                <p className="text-slate-400 text-sm mt-2">
                  Alert triggered when suspected comments exceed this threshold
                </p>
              </div>
            </div>

            {/* Statistics Grid */}
            <div className="mb-8 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {/* Total Messages */}
              <div className="bg-gradient-to-br from-blue-900 to-blue-800 rounded-lg p-6 border border-blue-600/30">
                <p className="text-blue-300 text-sm font-semibold mb-2">TOTAL MESSAGES</p>
                <p className="text-4xl font-bold text-blue-100">{selectedSession.total_comments}</p>
                <p className="text-blue-300 text-xs mt-2">In current session</p>
              </div>

              {/* Safe Messages */}
              <div className="bg-gradient-to-br from-green-900 to-green-800 rounded-lg p-6 border border-green-600/30">
                <p className="text-green-300 text-sm font-semibold mb-2">SAFE</p>
                <p className="text-4xl font-bold text-green-100">{selectedSession.safe_comments}</p>
                <p className="text-green-300 text-xs mt-2">
                  {((selectedSession.safe_comments / selectedSession.total_comments) * 100).toFixed(1)}%
                </p>
              </div>

              {/* Suspected Messages */}
              <div className="bg-gradient-to-br from-red-900 to-red-800 rounded-lg p-6 border border-red-600/30">
                <p className="text-red-300 text-sm font-semibold mb-2">SUSPECTED</p>
                <p className="text-4xl font-bold text-red-100">{selectedSession.suspected_comments}</p>
                <p className="text-red-300 text-xs mt-2">
                  {((selectedSession.suspected_comments / selectedSession.total_comments) * 100).toFixed(1)}%
                </p>
              </div>

              {/* Detection Rate */}
              <div className="bg-gradient-to-br from-yellow-900 to-yellow-800 rounded-lg p-6 border border-yellow-600/30">
                <p className="text-yellow-300 text-sm font-semibold mb-2">DETECTION RATE</p>
                <p className="text-4xl font-bold text-yellow-100">{selectedSession.detection_rate.toFixed(1)}%</p>
                <p className="text-yellow-300 text-xs mt-2">Promotion detection ratio</p>
              </div>
            </div>

            {/* Charts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
              {/* Timeline Chart */}
              <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
                <h3 className="text-white font-bold mb-4">Comment Volume Timeline</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#475569" />
                    <XAxis dataKey="time" stroke="#94a3b8" />
                    <YAxis stroke="#94a3b8" />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#1e293b',
                        border: '1px solid #475569',
                        borderRadius: '8px',
                      }}
                      labelStyle={{ color: '#e2e8f0' }}
                    />
                    <Legend />
                    <Line type="monotone" dataKey="safe" stroke="#22c55e" strokeWidth={2} />
                    <Line type="monotone" dataKey="suspected" stroke="#ef4444" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>

              {/* Status Distribution */}
              <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
                <h3 className="text-white font-bold mb-4">Message Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart
                    data={[
                      {
                        status: 'Safe',
                        count: selectedSession.safe_comments,
                        fill: '#22c55e',
                      },
                      {
                        status: 'Suspected',
                        count: selectedSession.suspected_comments,
                        fill: '#ef4444',
                      },
                      {
                        status: 'Blocked',
                        count: selectedSession.blocked_comments,
                        fill: '#7c2d12',
                      },
                    ]}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#475569" />
                    <XAxis dataKey="status" stroke="#94a3b8" />
                    <YAxis stroke="#94a3b8" />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#1e293b',
                        border: '1px solid #475569',
                        borderRadius: '8px',
                      }}
                      labelStyle={{ color: '#e2e8f0' }}
                    />
                    <Bar dataKey="count" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Moderator Log */}
            <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
              <h3 className="text-white font-bold mb-4">Moderation Log</h3>
              <div className="space-y-3">
                {[
                  { time: '14:35:42', action: 'ALERT', message: 'Promotion spike detected (12 messages/min)' },
                  { time: '14:32:08', action: 'DETECTION', message: 'New suspected comment from user_xyz' },
                  { time: '14:28:15', action: 'STARTED', message: 'Live moderation started' },
                ].map((log, idx) => (
                  <div key={idx} className="bg-slate-700 rounded p-3 flex items-start gap-3">
                    <span className="text-slate-400 text-xs font-mono min-w-fit">{log.time}</span>
                    <div className="flex-1">
                      <p className="text-white text-sm">
                        <span className={`font-bold ${
                          log.action === 'ALERT' ? 'text-red-400' :
                          log.action === 'DETECTION' ? 'text-yellow-400' :
                          'text-green-400'
                        }`}>
                          [{log.action}]
                        </span>{' '}
                        {log.message}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
