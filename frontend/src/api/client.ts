import axios, { AxiosInstance } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

const axiosInstance: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add request interceptor for error handling
axiosInstance.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 429) {
      console.error('Rate limit exceeded. Please try again later.')
    }
    return Promise.reject(error)
  }
)

export const apiClient = {
  // Videos API
  analyzeVideo: (url: string, maxComments: number = 100) =>
    axiosInstance.post('/videos/analyze', {
      url,
      max_comments: maxComments,
    }),

  getVideo: (videoId: string) =>
    axiosInstance.get(`/videos/${videoId}`),

  listVideos: (skip: number = 0, limit: number = 10) =>
    axiosInstance.get('/videos', { params: { skip, limit } }),

  deleteVideo: (videoId: string) =>
    axiosInstance.delete(`/videos/${videoId}`),

  // Comments API
  getVideoComments: (
    videoId: string,
    status?: string,
    search?: string,
    sort?: string,
    skip: number = 0,
    limit: number = 20
  ) =>
    axiosInstance.get(`/videos/${videoId}/comments`, {
      params: { status, search, sort, skip, limit },
    }),

  getCommentDetail: (videoId: string, commentId: number, showOriginal: boolean = false) =>
    axiosInstance.get(`/videos/${videoId}/comments/${commentId}`, {
      params: { show_original: showOriginal },
    }),

  moderateComment: (videoId: string, commentId: number, newStatus: string, reason?: string) =>
    axiosInstance.post(`/videos/${videoId}/comments/${commentId}/moderate`, {
      new_status: newStatus,
      reason,
    }),

  // Predictions API
  predictComment: (text: string) =>
    axiosInstance.post('/predictions/predict', { text }),

  // Analytics API
  getVideoAnalytics: (videoId: string) =>
    axiosInstance.get(`/videos/${videoId}/analytics`),

  getSummaryAnalytics: () =>
    axiosInstance.get('/analytics/summary'),

  // Model Info API
  getModelInfo: () =>
    axiosInstance.get('/model-info'),

  // Health check
  healthCheck: () =>
    axiosInstance.get('/health'),
}

export default apiClient
