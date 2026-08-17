import { Link } from 'react-router-dom'
import { Video } from '@/types/index'
import { ExternalLink } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'

interface RecentVideosCardProps {
  videos: Video[]
}

export default function RecentVideosCard({ videos }: RecentVideosCardProps) {
  return (
    <div className="bg-white rounded-lg overflow-hidden border border-gray-200">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-gray-50 border-b border-gray-200">
            <tr>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Title</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Channel</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Comments</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Analyzed</th>
              <th className="px-6 py-3 text-right text-sm font-semibold text-gray-900">Action</th>
            </tr>
          </thead>
          <tbody>
            {videos.map((video) => (
              <tr key={video.id} className="border-b border-gray-200 hover:bg-gray-50 transition-colors">
                <td className="px-6 py-4">
                  <div className="flex items-center gap-3">
                    {video.thumbnail && (
                      <img
                        src={video.thumbnail}
                        alt={video.title}
                        className="w-12 h-12 rounded object-cover"
                      />
                    )}
                    <div>
                      <p className="font-medium text-gray-900 line-clamp-1">{video.title}</p>
                      <p className="text-xs text-gray-500">{video.video_id}</p>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4 text-sm text-gray-600">{video.channel}</td>
                <td className="px-6 py-4 text-sm font-medium text-gray-900">{video.total_comments}</td>
                <td className="px-6 py-4 text-sm text-gray-600">
                  {formatDistanceToNow(new Date(video.analyzed_at), { addSuffix: true })}
                </td>
                <td className="px-6 py-4 text-right">
                  <Link
                    to={`/moderation?video=${video.video_id}`}
                    className="inline-flex items-center gap-2 px-3 py-2 text-sm bg-blue-50 text-blue-600 hover:bg-blue-100 rounded-lg transition-colors"
                  >
                    Review
                    <ExternalLink className="w-4 h-4" />
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
