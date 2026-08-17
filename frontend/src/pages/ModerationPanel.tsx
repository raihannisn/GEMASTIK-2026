import { useState, useMemo } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useGetVideoComments, useGetVideo, useModerateComment } from '@hooks/useApi'
import { Search, Filter, ArrowUpDown, Eye, EyeOff } from 'lucide-react'
import LoadingSpinner from '@components/Common/LoadingSpinner'
import ErrorMessage from '@components/Common/ErrorMessage'
import CommentCard from '@components/Comments/CommentCard'

export default function ModerationPanel() {
  const [searchParams] = useSearchParams()
  const videoId = searchParams.get('video') || ''

  const [statusFilter, setStatusFilter] = useState<string>('ALL')
  const [searchTerm, setSearchTerm] = useState('')
  const [sortBy, setSortBy] = useState('recent')
  const [showMasked, setShowMasked] = useState(true)
  const [page, setPage] = useState(0)
  const limit = 20

  const { data: video, loading: videoLoading } = useGetVideo(videoId)
  const { data: comments, loading: commentsLoading, refetch } = useGetVideoComments(
    videoId,
    statusFilter !== 'ALL' ? statusFilter : undefined,
    searchTerm,
    sortBy,
    page * limit,
    limit
  )
  const { moderate } = useModerateComment()

  const handleModerate = async (commentId: number, newStatus: string) => {
    try {
      await moderate(videoId, commentId, newStatus)
      refetch()
    } catch (err) {
      console.error('Failed to moderate comment:', err)
    }
  }

  // Filter and sort locally if needed
  const filteredComments = useMemo(() => {
    if (!comments) return []

    let filtered = [...comments]

    // Additional client-side filtering
    if (searchTerm) {
      filtered = filtered.filter(c => {
        const text = 'text' in c ? c.text : 'Komentar ini disembunyikan...'
        return text.toLowerCase().includes(searchTerm.toLowerCase())
      })
    }

    return filtered
  }, [comments, searchTerm])

  if (!videoId) {
    return (
      <div className="p-6">
        <ErrorMessage message="No video selected. Please analyze a video first." />
      </div>
    )
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Comment Moderation</h1>
        <p className="text-gray-600">Review and manage video comments</p>
      </div>

      {/* Video Info */}
      {videoLoading ? (
        <LoadingSpinner />
      ) : video ? (
        <div className="bg-white rounded-lg border border-gray-200 p-6 flex gap-4">
          {video.thumbnail && (
            <img
              src={video.thumbnail}
              alt={video.title}
              className="w-32 h-24 rounded object-cover"
            />
          )}
          <div className="flex-1">
            <h2 className="text-lg font-bold text-gray-900">{video.title}</h2>
            <p className="text-gray-600 text-sm">{video.channel}</p>
            <p className="text-gray-500 text-sm mt-2">
              Total comments: <strong>{video.total_comments}</strong>
            </p>
          </div>
        </div>
      ) : null}

      {/* Controls */}
      <div className="bg-white rounded-lg border border-gray-200 p-6 space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Search */}
          <div className="col-span-1 md:col-span-2 lg:col-span-1">
            <label className="block text-sm font-medium text-gray-900 mb-2">Search</label>
            <div className="relative">
              <Search className="absolute left-3 top-3 w-5 h-5 text-gray-400" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => {
                  setSearchTerm(e.target.value)
                  setPage(0)
                }}
                placeholder="Search comments..."
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          {/* Status Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-900 mb-2 flex items-center gap-2">
              <Filter className="w-4 h-4" /> Status
            </label>
            <select
              value={statusFilter}
              onChange={(e) => {
                setStatusFilter(e.target.value)
                setPage(0)
              }}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="ALL">All Comments</option>
              <option value="SAFE">Safe</option>
              <option value="SUSPECTED">Suspected</option>
              <option value="BLOCKED">Blocked</option>
            </select>
          </div>

          {/* Sort */}
          <div>
            <label className="block text-sm font-medium text-gray-900 mb-2 flex items-center gap-2">
              <ArrowUpDown className="w-4 h-4" /> Sort
            </label>
            <select
              value={sortBy}
              onChange={(e) => {
                setSortBy(e.target.value)
                setPage(0)
              }}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="recent">Most Recent</option>
              <option value="liked">Most Liked</option>
              <option value="risk">Highest Risk</option>
            </select>
          </div>

          {/* Visibility Toggle */}
          <div>
            <label className="block text-sm font-medium text-gray-900 mb-2 flex items-center gap-2">
              {showMasked ? <Eye className="w-4 h-4" /> : <EyeOff className="w-4 h-4" />}
              Display
            </label>
            <button
              onClick={() => setShowMasked(!showMasked)}
              className={`w-full px-4 py-2 border rounded-lg transition-colors ${
                showMasked
                  ? 'bg-blue-50 border-blue-300 text-blue-600 font-medium'
                  : 'bg-gray-50 border-gray-300 text-gray-600'
              }`}
            >
              {showMasked ? 'Show Masked' : 'Hide Masked'}
            </button>
          </div>
        </div>
      </div>

      {/* Comments List */}
      <div className="space-y-4">
        {commentsLoading ? (
          <LoadingSpinner />
        ) : filteredComments && filteredComments.length > 0 ? (
          <>
            <p className="text-sm text-gray-600">
              Showing {filteredComments.length} comments
            </p>
            {filteredComments.map((comment) => (
              <CommentCard
                key={comment.id}
                comment={comment}
                onModerate={handleModerate}
                showMasked={showMasked}
              />
            ))}

            {/* Pagination */}
            <div className="flex justify-center gap-4 mt-8">
              <button
                onClick={() => setPage(Math.max(0, page - 1))}
                disabled={page === 0}
                className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                Previous
              </button>
              <span className="px-4 py-2 text-gray-600">
                Page {page + 1}
              </span>
              <button
                onClick={() => setPage(page + 1)}
                disabled={filteredComments.length < limit}
                className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                Next
              </button>
            </div>
          </>
        ) : (
          <div className="text-center py-12">
            <p className="text-gray-500 mb-4">No comments found</p>
            {searchTerm && (
              <button
                onClick={() => setSearchTerm('')}
                className="text-blue-600 hover:text-blue-700"
              >
                Clear search
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
