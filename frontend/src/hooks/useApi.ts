import { useState, useCallback, useEffect } from 'react'
import apiClient from '@api/client'
import {
  Video,
  Comment,
  MaskedComment,
  VideoAnalytics,
  SummaryAnalytics,
  PredictionResult,
  ModelInfo,
  AnalysisResult,
} from '@/types/index'

interface UseAsyncState<T> {
  data: T | null
  loading: boolean
  error: string | null
}

export const useAnalyzeVideo = () => {
  const [state, setState] = useState<UseAsyncState<AnalysisResult>>({
    data: null,
    loading: false,
    error: null,
  })

  const analyze = useCallback(async (url: string, maxComments: number = 100) => {
    setState({ data: null, loading: true, error: null })
    try {
      const response = await apiClient.analyzeVideo(url, maxComments)
      setState({ data: response.data, loading: false, error: null })
      return response.data
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to analyze video'
      setState({ data: null, loading: false, error: errorMessage })
      throw error
    }
  }, [])

  return { ...state, analyze }
}

export const useGetVideo = (videoId: string) => {
  const [state, setState] = useState<UseAsyncState<Video>>({
    data: null,
    loading: true,
    error: null,
  })

  const refetch = useCallback(async () => {
    setState(prev => ({ ...prev, loading: true }))
    try {
      const response = await apiClient.getVideo(videoId)
      setState({ data: response.data, loading: false, error: null })
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to fetch video'
      setState({ data: null, loading: false, error: errorMessage })
    }
  }, [videoId])

  useEffect(() => {
    refetch()
  }, [refetch])

  return { ...state, refetch }
}

export const useListVideos = (skip: number = 0, limit: number = 10) => {
  const [state, setState] = useState<UseAsyncState<Video[]>>({
    data: null,
    loading: true,
    error: null,
  })

  const refetch = useCallback(async () => {
    setState(prev => ({ ...prev, loading: true }))
    try {
      const response = await apiClient.listVideos(skip, limit)
      setState({ data: response.data, loading: false, error: null })
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to fetch videos'
      setState({ data: null, loading: false, error: errorMessage })
    }
  }, [skip, limit])

  useEffect(() => {
    refetch()
  }, [refetch])

  return { ...state, refetch }
}

export const useGetVideoComments = (
  videoId: string,
  status?: string,
  search?: string,
  sort?: string,
  skip: number = 0,
  limit: number = 20
) => {
  const [state, setState] = useState<UseAsyncState<(Comment | MaskedComment)[]>>({
    data: null,
    loading: true,
    error: null,
  })

  const refetch = useCallback(async () => {
    setState(prev => ({ ...prev, loading: true }))
    try {
      const response = await apiClient.getVideoComments(videoId, status, search, sort, skip, limit)
      setState({ data: response.data, loading: false, error: null })
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to fetch comments'
      setState({ data: null, loading: false, error: errorMessage })
    }
  }, [videoId, status, search, sort, skip, limit])

  useEffect(() => {
    refetch()
  }, [refetch])

  return { ...state, refetch }
}

export const useGetCommentDetail = (videoId: string, commentId: number) => {
  const [state, setState] = useState<UseAsyncState<Comment | MaskedComment>>({
    data: null,
    loading: true,
    error: null,
  })

  const refetch = useCallback(async (showOriginal: boolean = false) => {
    setState(prev => ({ ...prev, loading: true }))
    try {
      const response = await apiClient.getCommentDetail(videoId, commentId, showOriginal)
      setState({ data: response.data, loading: false, error: null })
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to fetch comment'
      setState({ data: null, loading: false, error: errorMessage })
    }
  }, [videoId, commentId])

  useEffect(() => {
    refetch()
  }, [refetch])

  return { ...state, refetch }
}

export const useModerateComment = () => {
  const [state, setState] = useState<UseAsyncState<any>>({
    data: null,
    loading: false,
    error: null,
  })

  const moderate = useCallback(async (videoId: string, commentId: number, newStatus: string, reason?: string) => {
    setState({ data: null, loading: true, error: null })
    try {
      const response = await apiClient.moderateComment(videoId, commentId, newStatus, reason)
      setState({ data: response.data, loading: false, error: null })
      return response.data
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to moderate comment'
      setState({ data: null, loading: false, error: errorMessage })
      throw error
    }
  }, [])

  return { ...state, moderate }
}

export const usePredictComment = () => {
  const [state, setState] = useState<UseAsyncState<PredictionResult>>({
    data: null,
    loading: false,
    error: null,
  })

  const predict = useCallback(async (text: string) => {
    setState({ data: null, loading: true, error: null })
    try {
      const response = await apiClient.predictComment(text)
      setState({ data: response.data, loading: false, error: null })
      return response.data
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to predict comment'
      setState({ data: null, loading: false, error: errorMessage })
      throw error
    }
  }, [])

  return { ...state, predict }
}

export const useGetVideoAnalytics = (videoId: string) => {
  const [state, setState] = useState<UseAsyncState<VideoAnalytics>>({
    data: null,
    loading: true,
    error: null,
  })

  const refetch = useCallback(async () => {
    setState(prev => ({ ...prev, loading: true }))
    try {
      const response = await apiClient.getVideoAnalytics(videoId)
      setState({ data: response.data, loading: false, error: null })
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to fetch analytics'
      setState({ data: null, loading: false, error: errorMessage })
    }
  }, [videoId])

  useEffect(() => {
    refetch()
  }, [refetch])

  return { ...state, refetch }
}

export const useGetSummaryAnalytics = () => {
  const [state, setState] = useState<UseAsyncState<SummaryAnalytics>>({
    data: null,
    loading: true,
    error: null,
  })

  const refetch = useCallback(async () => {
    setState(prev => ({ ...prev, loading: true }))
    try {
      const response = await apiClient.getSummaryAnalytics()
      setState({ data: response.data, loading: false, error: null })
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to fetch analytics'
      setState({ data: null, loading: false, error: errorMessage })
    }
  }, [])

  useEffect(() => {
    refetch()
  }, [refetch])

  return { ...state, refetch }
}

export const useGetModelInfo = () => {
  const [state, setState] = useState<UseAsyncState<ModelInfo>>({
    data: null,
    loading: true,
    error: null,
  })

  const refetch = useCallback(async () => {
    setState(prev => ({ ...prev, loading: true }))
    try {
      const response = await apiClient.getModelInfo()
      setState({ data: response.data, loading: false, error: null })
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to fetch model info'
      setState({ data: null, loading: false, error: errorMessage })
    }
  }, [])

  useEffect(() => {
    refetch()
  }, [refetch])

  return { ...state, refetch }
}
