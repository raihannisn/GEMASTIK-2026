import { useState } from 'react'
import { Comment, MaskedComment, ModerationStatus } from '@/types/index'
import { Eye, ThumbsUp, Clock, MoreVertical } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'

interface CommentCardProps {
  comment: Comment | MaskedComment
  onModerate: (commentId: number, newStatus: string) => void
  showMasked: boolean
}

export default function CommentCard({ comment, onModerate }: CommentCardProps) {
  const [showOriginal, setShowOriginal] = useState(false)
  const [showMenu, setShowMenu] = useState(false)

  const isMasked = 'is_masked' in comment && comment.is_masked
  const isSuspected = comment.moderation_status === ModerationStatus.SUSPECTED_PROMOTION

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'SAFE':
        return 'bg-green-100 text-green-800 border-green-300'
      case 'SUSPECTED_PROMOTION':
        return 'bg-red-100 text-red-800 border-red-300'
      case 'BLOCKED':
        return 'bg-gray-100 text-gray-800 border-gray-300'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-300'
    }
  }

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'SUSPECTED_PROMOTION':
        return 'Suspected Promotion'
      default:
        return status
    }
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-start gap-4 flex-1">
          {/* Avatar */}
          <div className="w-10 h-10 rounded-full bg-gray-300 flex-shrink-0 flex items-center justify-center text-gray-600 font-semibold">
            {comment.author.charAt(0).toUpperCase()}
          </div>

          {/* Author & Metadata */}
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-2">
              <p className="font-semibold text-gray-900">@{comment.author}</p>
              <span className={`px-2 py-1 rounded-full text-xs font-medium border ${getStatusColor(comment.moderation_status)}`}>
                {getStatusLabel(comment.moderation_status)}
              </span>
            </div>

            <div className="flex items-center gap-4 text-xs text-gray-500 mb-3">
              <div className="flex items-center gap-1">
                <Clock className="w-3 h-3" />
                {formatDistanceToNow(new Date(comment.published_at), { addSuffix: true })}
              </div>
              <div className="flex items-center gap-1">
                <ThumbsUp className="w-3 h-3" />
                {comment.like_count} likes
              </div>
              {comment.risk_score !== undefined && (
                <div className="text-xs">
                  Risk: <span className="font-semibold">{(comment.risk_score * 100).toFixed(0)}%</span>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Actions Menu */}
        <div className="relative">
          <button
            onClick={() => setShowMenu(!showMenu)}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <MoreVertical className="w-4 h-4 text-gray-600" />
          </button>

          {showMenu && (
            <div className="absolute right-0 top-full mt-2 bg-white border border-gray-200 rounded-lg shadow-lg z-10 min-w-[200px]">
              {isSuspected && (
                <button
                  onClick={() => {
                    onModerate(comment.id, 'SAFE')
                    setShowMenu(false)
                  }}
                  className="w-full text-left px-4 py-2 hover:bg-green-50 text-green-700 text-sm transition-colors border-b border-gray-100"
                >
                  Mark as Safe
                </button>
              )}
              {!isSuspected && (
                <button
                  onClick={() => {
                    onModerate(comment.id, 'SUSPECTED_PROMOTION')
                    setShowMenu(false)
                  }}
                  className="w-full text-left px-4 py-2 hover:bg-red-50 text-red-700 text-sm transition-colors border-b border-gray-100"
                >
                  Mark as Suspected
                </button>
              )}
              {isSuspected && isMasked && showOriginal && (
                <button
                  onClick={() => setShowOriginal(false)}
                  className="w-full text-left px-4 py-2 hover:bg-blue-50 text-blue-700 text-sm transition-colors"
                >
                  Hide Original Content
                </button>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Comment Text */}
      <div className="bg-gray-50 rounded-lg p-4 mb-4 border border-gray-100">
        <p className="text-gray-800 whitespace-pre-wrap break-words text-sm">
          {isMasked && !showOriginal ? comment.text : ('text' in comment ? comment.text : 'Original content hidden')}
        </p>
      </div>

      {/* Show Original Button (for masked comments) */}
      {isMasked && isSuspected && (
        <button
          onClick={() => setShowOriginal(!showOriginal)}
          className="flex items-center gap-2 text-sm text-blue-600 hover:text-blue-700 font-medium transition-colors"
        >
          <Eye className="w-4 h-4" />
          {showOriginal ? 'Hide Original Content' : 'Show Original Content'}
        </button>
      )}

      {/* Additional Info */}
      {isSuspected && (
        <div className="mt-4 pt-4 border-t border-gray-100">
          <p className="text-sm text-gray-600 mb-2">
            <strong>Why flagged:</strong> Text classification model detected patterns associated with online gambling promotion.
          </p>
          {comment.confidence_score !== undefined && (
            <p className="text-xs text-gray-500">
              Model Decision Score: {comment.confidence_score.toFixed(3)}
            </p>
          )}
        </div>
      )}
    </div>
  )
}
