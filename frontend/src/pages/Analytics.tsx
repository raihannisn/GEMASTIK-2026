import { useGetSummaryAnalytics, useListVideos } from '@hooks/useApi'
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { MessageSquare, AlertTriangle, CheckCircle, TrendingUp } from 'lucide-react'
import StatCard from '@components/Cards/StatCard'
import LoadingSpinner from '@components/Common/LoadingSpinner'
import ErrorMessage from '@components/Common/ErrorMessage'

export default function Analytics() {
  const { data: analytics, loading: analyticsLoading, error: analyticsError } = useGetSummaryAnalytics()
  const { data: videos } = useListVideos(0, 100)

  const pieData = analytics ? [
    { name: 'Safe', value: analytics.safe_comments },
    { name: 'Suspected', value: analytics.suspected_comments },
  ] : []

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Analytics Dashboard</h1>
        <p className="text-gray-600">
          Overview of model performance and detection statistics
        </p>
      </div>

      {/* Statistics Cards */}
      {analyticsError && <ErrorMessage message={analyticsError} />}

      {analyticsLoading ? (
        <LoadingSpinner />
      ) : analytics ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            icon={<MessageSquare className="w-6 h-6" />}
            label="Total Comments"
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
            label="Suspected"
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

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Pie Chart */}
        {analytics && (
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-6">Comment Distribution</h2>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  <Cell fill="#10b981" />
                  <Cell fill="#ef4444" />
                </Pie>
                <Tooltip formatter={(value: number) => value.toLocaleString()} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        )}

        {/* Bar Chart */}
        {videos && videos.length > 0 && (
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-6">Comments by Video</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={videos.slice(0, 5).map(v => ({
                name: v.title.substring(0, 15) + '...',
                comments: v.total_comments,
              }))}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" angle={-45} textAnchor="end" height={60} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="comments" fill="#0ea5e9" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {/* Detailed Metrics */}
      {analytics && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-6">Detailed Metrics</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div className="border-l-4 border-blue-500 pl-4">
              <p className="text-sm text-gray-600 mb-1">Total Videos Analyzed</p>
              <p className="text-2xl font-bold text-gray-900">
                {analytics.total_comments_analyzed > 0 ? 'N/A' : '0'}
              </p>
            </div>
            <div className="border-l-4 border-green-500 pl-4">
              <p className="text-sm text-gray-600 mb-1">Safe Percentage</p>
              <p className="text-2xl font-bold text-green-600">
                {analytics.total_comments_analyzed > 0
                  ? ((analytics.safe_comments / analytics.total_comments_analyzed) * 100).toFixed(1)
                  : '0'}%
              </p>
            </div>
            <div className="border-l-4 border-red-500 pl-4">
              <p className="text-sm text-gray-600 mb-1">Suspected Percentage</p>
              <p className="text-2xl font-bold text-red-600">
                {analytics.detection_rate.toFixed(1)}%
              </p>
            </div>
            <div className="border-l-4 border-yellow-500 pl-4">
              <p className="text-sm text-gray-600 mb-1">Average Risk Score</p>
              <p className="text-2xl font-bold text-yellow-600">
                {(analytics.average_risk_score * 100).toFixed(1)}%
              </p>
            </div>
            <div className="border-l-4 border-purple-500 pl-4">
              <p className="text-sm text-gray-600 mb-1">Model Accuracy</p>
              <p className="text-2xl font-bold text-purple-600">TBD</p>
            </div>
            <div className="border-l-4 border-indigo-500 pl-4">
              <p className="text-sm text-gray-600 mb-1">Last Updated</p>
              <p className="text-sm text-indigo-600 font-medium">Live Data</p>
            </div>
          </div>
        </div>
      )}

      {/* Summary */}
      <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg border border-blue-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Summary</h2>
        <p className="text-gray-700 mb-4">
          The JUDOL Comment Guard system has analyzed {analytics?.total_comments_analyzed.toLocaleString()} comments
          across multiple YouTube videos. The model successfully identified {analytics?.suspected_comments.toLocaleString()} comments
          suspected of containing online gambling promotion content, achieving a detection rate of {analytics?.detection_rate.toFixed(2)}%.
        </p>
        <p className="text-gray-700">
          This data demonstrates the effectiveness of machine learning approaches for content moderation and
          can be used to inform platform policies and community guidelines.
        </p>
      </div>
    </div>
  )
}
