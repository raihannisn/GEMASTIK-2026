import { useGetSummaryAnalytics, useListVideos } from '@hooks/useApi'
import { MessageSquare, AlertTriangle, CheckCircle, TrendingUp } from 'lucide-react'
import StatCard from '@components/Cards/StatCard'
import RecentVideosCard from '@components/Cards/RecentVideosCard'
import LoadingSpinner from '@components/Common/LoadingSpinner'
import ErrorMessage from '@components/Common/ErrorMessage'

export default function Dashboard() {
  const { data: analytics, loading: analyticsLoading, error: analyticsError } = useGetSummaryAnalytics()
  const { data: videos, loading: videosLoading, error: videosError } = useListVideos(0, 5)

  return (
    <div className="p-6 space-y-6">
      {/* Hero Section */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 rounded-lg p-8 text-white">
        <h1 className="text-3xl font-bold mb-2">
          Welcome to JUDOL Comment Guard
        </h1>
        <p className="text-blue-100">
          AI-powered YouTube comment moderation system for detecting online gambling promotion
        </p>
      </div>

      {/* Statistics Section */}
      {analyticsError && <ErrorMessage message={analyticsError} />}
      
      {analyticsLoading ? (
        <LoadingSpinner />
      ) : analytics ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            icon={<MessageSquare className="w-6 h-6" />}
            label="Total Comments Analyzed"
            value={analytics.total_comments_analyzed.toLocaleString()}
            color="bg-blue-50"
            iconColor="text-blue-600"
          />
          <StatCard
            icon={<CheckCircle className="w-6 h-6" />}
            label="Safe Comments"
            value={analytics.safe_comments.toLocaleString()}
            color="bg-green-50"
            iconColor="text-green-600"
          />
          <StatCard
            icon={<AlertTriangle className="w-6 h-6" />}
            label="Suspected Promotion"
            value={analytics.suspected_comments.toLocaleString()}
            color="bg-red-50"
            iconColor="text-red-600"
          />
          <StatCard
            icon={<TrendingUp className="w-6 h-6" />}
            label="Detection Rate"
            value={`${analytics.detection_rate.toFixed(2)}%`}
            color="bg-yellow-50"
            iconColor="text-yellow-600"
          />
        </div>
      ) : null}

      {/* Recent Videos Section */}
      <div>
        <h2 className="text-xl font-bold text-gray-900 mb-4">Recent Videos</h2>
        {videosError && <ErrorMessage message={videosError} />}
        
        {videosLoading ? (
          <LoadingSpinner />
        ) : videos && videos.length > 0 ? (
          <RecentVideosCard videos={videos} />
        ) : (
          <div className="bg-white rounded-lg p-8 text-center">
            <p className="text-gray-500 mb-4">No videos analyzed yet</p>
            <a
              href="/analyze"
              className="inline-block px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              Start Analyzing
            </a>
          </div>
        )}
      </div>

      {/* Information Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">How It Works</h3>
          <ol className="space-y-3 text-sm text-gray-600">
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 font-medium">1</span>
              <span>Paste a YouTube video URL</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 font-medium">2</span>
              <span>Our AI analyzes comments using ML model</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 font-medium">3</span>
              <span>View results and manage moderation</span>
            </li>
            <li className="flex gap-3">
              <span className="flex-shrink-0 w-6 h-6 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 font-medium">4</span>
              <span>Export analytics and reports</span>
            </li>
          </ol>
        </div>

        <div className="bg-white rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Model Information</h3>
          <ul className="space-y-2 text-sm text-gray-600">
            <li><strong>Model:</strong> TF-IDF + LinearSVC</li>
            <li><strong>Input:</strong> YouTube Comment Text</li>
            <li><strong>Output:</strong> Binary Classification</li>
            <li><strong>Classes:</strong> Safe / Suspected Promotion</li>
            <li className="pt-2">
              <a href="/model-info" className="text-blue-600 hover:text-blue-700 font-medium">
                View detailed model metrics →
              </a>
            </li>
          </ul>
        </div>
      </div>
    </div>
  )
}
