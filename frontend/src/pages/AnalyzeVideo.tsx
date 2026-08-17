import { useState } from 'react'
import { useAnalyzeVideo } from '@hooks/useApi'
import { useNavigate } from 'react-router-dom'
import { Play, CheckCircle, Loader } from 'lucide-react'
import LoadingSpinner from '@components/Common/LoadingSpinner'
import ErrorMessage from '@components/Common/ErrorMessage'

export default function AnalyzeVideo() {
  const [url, setUrl] = useState('')
  const [maxComments, setMaxComments] = useState('100')
  const { data, loading, error, analyze } = useAnalyzeVideo()
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!url.trim()) {
      return
    }

    try {
      await analyze(url, parseInt(maxComments))
    } catch (err) {
      // Error is handled by the hook
    }
  }

  const handleNavigateToModeration = () => {
    if (data?.video_id) {
      navigate(`/moderation?video=${data.video_id}`)
    }
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Analyze Video</h1>
        <p className="text-gray-600">
          Enter a YouTube video URL to analyze comments and detect online gambling promotion
        </p>
      </div>

      {/* Form Section */}
      <div className="bg-white rounded-lg border border-gray-200 p-8">
        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-900 mb-2">
              YouTube Video URL or Video ID
            </label>
            <input
              type="text"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://www.youtube.com/watch?v=... or dQw4w9WgXcQ"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              disabled={loading}
            />
            <p className="text-xs text-gray-500 mt-2">
              Supports: Full URL, short URL (youtu.be), or direct Video ID
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-900 mb-2">
              Maximum Comments to Analyze
            </label>
            <input
              type="number"
              value={maxComments}
              onChange={(e) => setMaxComments(e.target.value)}
              min="10"
              max="10000"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              disabled={loading}
            />
            <p className="text-xs text-gray-500 mt-2">
              Default: 100, Maximum: 10,000 (higher values take longer)
            </p>
          </div>

          <button
            type="submit"
            disabled={loading || !url.trim()}
            className="w-full flex items-center justify-center gap-2 px-6 py-3 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? (
              <>
                <Loader className="w-5 h-5 animate-spin" />
                Analyzing...
              </>
            ) : (
              <>
                <Play className="w-5 h-5" />
                Analyze Video
              </>
            )}
          </button>
        </form>
      </div>

      {/* Error Section */}
      {error && <ErrorMessage message={error} />}

      {/* Loading Section */}
      {loading && (
        <div className="bg-white rounded-lg border border-gray-200 p-8">
          <LoadingSpinner />
          <p className="text-center text-gray-600 mt-4">
            Fetching video information and analyzing comments...
          </p>
        </div>
      )}

      {/* Results Section */}
      {data && !loading && (
        <div className="bg-white rounded-lg border border-gray-200 p-8 space-y-6">
          <div className="flex items-start gap-4">
            <CheckCircle className="w-8 h-8 text-green-600 flex-shrink-0 mt-1" />
            <div>
              <h2 className="text-xl font-bold text-gray-900">Analysis Complete</h2>
              <p className="text-gray-600">Video has been successfully analyzed</p>
            </div>
          </div>

          {/* Video Information */}
          <div className="bg-gray-50 rounded-lg p-6 space-y-4">
            <h3 className="font-semibold text-gray-900">Video Information</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-600">Title</p>
                <p className="font-medium text-gray-900">{data.title}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Channel</p>
                <p className="font-medium text-gray-900">{data.channel}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Video ID</p>
                <p className="font-medium text-gray-900 font-mono text-sm">{data.video_id}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Analyzed At</p>
                <p className="font-medium text-gray-900">
                  {new Date(data.analyzed_at).toLocaleString()}
                </p>
              </div>
            </div>
          </div>

          {/* Statistics */}
          <div className="space-y-4">
            <h3 className="font-semibold text-gray-900">Analysis Results</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="bg-blue-50 rounded-lg p-4">
                <p className="text-sm text-gray-600 mb-2">Total Comments</p>
                <p className="text-2xl font-bold text-blue-600">{data.total_comments_analyzed}</p>
              </div>
              <div className="bg-green-50 rounded-lg p-4">
                <p className="text-sm text-gray-600 mb-2">Safe</p>
                <p className="text-2xl font-bold text-green-600">{data.safe_comments}</p>
              </div>
              <div className="bg-red-50 rounded-lg p-4">
                <p className="text-sm text-gray-600 mb-2">Suspected</p>
                <p className="text-2xl font-bold text-red-600">{data.suspected_comments}</p>
              </div>
              <div className="bg-yellow-50 rounded-lg p-4">
                <p className="text-sm text-gray-600 mb-2">Detection Rate</p>
                <p className="text-2xl font-bold text-yellow-600">
                  {data.detection_rate.toFixed(2)}%
                </p>
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex gap-4">
            <button
              onClick={handleNavigateToModeration}
              className="flex-1 px-6 py-3 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 transition-colors"
            >
              Review Comments
            </button>
            <button
              onClick={() => {
                setUrl('')
                setMaxComments('100')
              }}
              className="flex-1 px-6 py-3 bg-gray-200 text-gray-900 font-medium rounded-lg hover:bg-gray-300 transition-colors"
            >
              Analyze Another
            </button>
          </div>
        </div>
      )}

      {/* Information Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-blue-50 rounded-lg p-6 border border-blue-200">
          <h3 className="font-semibold text-blue-900 mb-3">Supported URL Formats</h3>
          <ul className="text-sm text-blue-800 space-y-2">
            <li>• https://www.youtube.com/watch?v=dQw4w9WgXcQ</li>
            <li>• https://youtu.be/dQw4w9WgXcQ</li>
            <li>• dQw4w9WgXcQ (direct video ID)</li>
          </ul>
        </div>

        <div className="bg-amber-50 rounded-lg p-6 border border-amber-200">
          <h3 className="font-semibold text-amber-900 mb-3">Important Notes</h3>
          <ul className="text-sm text-amber-800 space-y-2">
            <li>• Requires valid YouTube API key in environment</li>
            <li>• Comments must be enabled on the video</li>
            <li>• Analysis time depends on comment count</li>
            <li>• Results are stored for future reference</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
