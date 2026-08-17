import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

export default function LivestreamMonitor() {
  const navigate = useNavigate();
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleStartMonitoring = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setIsLoading(true);

    try {
      const response = await axios.post('http://localhost:8000/api/v1/livestream/start', {
        youtube_url: youtubeUrl,
      });

      const data = response.data;
      
      setSuccess(`✅ Livestream detected: ${data.title}`);
      
      // Redirect to livestream viewer after 2 seconds
      setTimeout(() => {
        navigate(`/livestream/viewer/${data.video_id}`, {
          state: { sessionId: data.session_id, streamInfo: data },
        });
      }, 2000);
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to start monitoring';
      setError(`❌ ${errorMessage}`);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-6">
      <div className="max-w-3xl mx-auto">
        {/* Header */}
        <div className="mb-12 text-center">
          <h1 className="text-4xl font-bold text-white mb-4">
            LIVESTREAM MONITOR
          </h1>
          <p className="text-slate-300 text-lg">
            Real-time YouTube Live Chat
          </p>
        </div>

        {/* Main Card */}
        <div className="bg-slate-800 rounded-lg shadow-2xl overflow-hidden border border-slate-700">
          {/* Card Header */}
          <div className="bg-gradient-to-r from-red-600 to-red-500 px-8 py-6">
            <h2 className="text-2xl font-bold text-white flex items-center gap-3">
              <span className="text-3xl">📹</span>
              Enter YouTube Live Stream
            </h2>
            <p className="text-red-100 mt-2">Paste a live stream URL or video ID to start monitoring</p>
          </div>

          {/* Card Body */}
          <div className="p-8">
            <form onSubmit={handleStartMonitoring} className="space-y-6">
              {/* Input Field */}
              <div>
                <label className="block text-white font-semibold mb-3">
                  YouTube Live URL or Video ID
                </label>
                <input
                  type="text"
                  value={youtubeUrl}
                  onChange={(e) => setYoutubeUrl(e.target.value)}
                  placeholder="e.g., https://www.youtube.com/watch?v=dQw4w9WgXcQ or dQw4w9WgXcQ"
                  className="w-full px-4 py-3 bg-slate-700 border-2 border-slate-600 rounded-lg text-white placeholder-slate-400 focus:border-red-500 focus:outline-none transition"
                  disabled={isLoading}
                />
                <p className="text-slate-400 text-sm mt-2">
                  Supports:
                  <br />• Full URLs: https://www.youtube.com/watch?v=VIDEO_ID
                  <br />• Short URLs: https://youtu.be/VIDEO_ID
                  <br />• Video IDs: VIDEO_ID directly
                </p>
              </div>

              {/* Error Message */}
              {error && (
                <div className="bg-red-900/30 border-l-4 border-red-500 p-4 rounded">
                  <p className="text-red-200 font-semibold">{error}</p>
                </div>
              )}

              {/* Success Message */}
              {success && (
                <div className="bg-green-900/30 border-l-4 border-green-500 p-4 rounded">
                  <p className="text-green-200 font-semibold">{success}</p>
                  <p className="text-green-200 text-sm">Redirecting to livestream viewer...</p>
                </div>
              )}

              {/* Submit Button */}
              <button
                type="submit"
                disabled={!youtubeUrl.trim() || isLoading}
                className={`w-full py-3 px-6 rounded-lg font-bold text-white transition flex items-center justify-center gap-3 ${
                  isLoading || !youtubeUrl.trim()
                    ? 'bg-slate-600 cursor-not-allowed opacity-50'
                    : 'bg-gradient-to-r from-red-600 to-red-500 hover:from-red-700 hover:to-red-600'
                }`}
              >
                {isLoading ? (
                  <>
                    <span className="animate-spin">⏳</span>
                    Validating Livestream...
                  </>
                ) : (
                  <>
                    Start Monitoring
                  </>
                )}
              </button>
            </form>

            {/* Info Box */}
            <div className="mt-8 bg-blue-900/20 border border-blue-500/30 rounded-lg p-6">
              <h3 className="text-blue-300 font-bold mb-3 flex items-center gap-2">
                How It Works
              </h3>
              <ul className="text-blue-200 space-y-2 text-sm">
                <li>✓ Validates if the video is currently live</li>
                <li>✓ Connects to YouTube Live Chat API</li>
                <li>✓ Processes comments in real-time using ML model</li>
                <li>✓ Filters suspected gambling promotion comments</li>
                <li>✓ Displays moderated live chat</li>
              </ul>
            </div>

            {/* Features */}
            <div className="mt-8 grid grid-cols-2 gap-4">
              <div className="bg-slate-700 rounded-lg p-4">
                <p className="text-white font-semibold">Real-Time Detection</p>
                <p className="text-slate-400 text-sm">Instant ML-based analysis</p>
              </div>
              <div className="bg-slate-700 rounded-lg p-4">
                <p className="text-white font-semibold">Live Dashboard</p>
                <p className="text-slate-400 text-sm">Monitor statistics in real-time</p>
              </div>
              <div className="bg-slate-700 rounded-lg p-4">
                <p className="text-white font-semibold">Smart Alerts</p>
                <p className="text-slate-400 text-sm">Promotion spike detection</p>
              </div>
              <div className="bg-slate-700 rounded-lg p-4">
                <p className="text-white font-semibold">Report Export</p>
                <p className="text-slate-400 text-sm">CSV & PDF reports</p>
              </div>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="mt-8 text-center text-slate-400 text-sm">
          <p>
            This  displays livestream using embedded YouTube player.
            <br />
            Comments are classified locally and not directly modified on YouTube.
          </p>
        </div>
      </div>
    </div>
  );
}
