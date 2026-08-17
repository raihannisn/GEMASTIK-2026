export enum ModerationStatus {
  SAFE = 'SAFE',
  SUSPECTED_PROMOTION = 'SUSPECTED_PROMOTION',
  BLOCKED = 'BLOCKED',
}

export enum SortOption {
  RECENT = 'recent',
  LIKED = 'liked',
  RISK = 'risk',
}

export interface Video {
  id: number
  video_id: string
  title: string
  channel: string
  channel_id?: string
  thumbnail?: string
  url: string
  total_comments: number
  analyzed_at: string
  created_at: string
  updated_at: string
}

export interface Comment {
  id: number
  comment_id: string
  video_id: number
  author: string
  author_id?: string
  text: string
  published_at: string
  like_count: number
  reply_count: number
  prediction: ModerationStatus
  moderation_status: ModerationStatus
  confidence_score?: number
  risk_score?: number
  is_flagged?: string
  analyzed_at: string
  created_at: string
}

export interface MaskedComment {
  id: number
  comment_id: string
  author: string
  published_at: string
  like_count: number
  moderation_status: ModerationStatus
  text: string
  is_masked: boolean
  confidence_score?: number
  risk_score?: number
}

export interface VideoAnalytics {
  video_id: string
  total_comments: number
  safe_comments: number
  suspected_comments: number
  blocked_comments: number
  detection_rate: number
  average_risk_score: number
  most_recent_update: string
}

export interface SummaryAnalytics {
  total_videos_analyzed: number
  total_comments_analyzed: number
  safe_comments: number
  suspected_comments: number
  detection_rate: number
  average_risk_score: number
}

export interface PredictionResult {
  text: string
  prediction: ModerationStatus
  confidence_score?: number
  risk_score?: number
  is_promotion: boolean
}

export interface ModelInfo {
  model_name: string
  input_type: string
  output_type: string
  classes: string[]
  accuracy?: number
  precision?: number
  recall?: number
  f1_score?: number
  description: string
  version: string
}

export interface AnalysisResult {
  video_id: string
  title: string
  channel: string
  total_comments_analyzed: number
  safe_comments: number
  suspected_comments: number
  blocked_comments: number
  detection_rate: number
  average_risk_score: number
  analyzed_at: string
}
