// Types matching the backend PipelineResponse schema

export interface StageResult {
  success: boolean
  execution_time: number
  error: string | null
}

// Context key shapes — mirrors backend agent schemas
export interface ProductIntelligence {
  product_name: string
  product_category: string
  short_description: string
  long_description: string
  target_problem: string
  key_features: string[]
  benefits: string[]
  use_cases: string[]
  competitive_advantages: string[]
  technical_stack: string[]
  supported_platforms: string[]
  pricing_model: string
  confidence_score: number
}

export interface AudienceStrategy {
  primary_audience: string
  secondary_audiences: string[]
  buyer_personas: string[]
  pain_points: string[]
  motivations: string[]
  recommended_tone: string
  messaging_angle: string
  value_proposition: string
  preferred_platforms: string[]
  preferred_content_formats: string[]
  technical_level: string
  customer_journey_stage: string
  confidence_score: number
}

export interface TrendResearch {
  trending_topics: string[]
  primary_keywords: string[]
  secondary_keywords: string[]
  long_tail_keywords: string[]
  market_opportunities: string[]
  recommended_hashtags: string[]
  industry_trends: string[]
  emerging_topics: string[]
  recommended_angles: string[]
  confidence_score: number
}

export interface ContentPlan {
  campaign_objective: string
  campaign_theme: string
  storytelling_angle: string
  content_pillars: string[]
  recommended_platforms: string[]
  posting_schedule: string
  hook_strategy: string
  cta_strategy: string
  blog_outline: string[]
  social_content_plan: string[]
  newsletter_outline: string[]
  hashtag_allocation: string[]
  success_metrics: string[]
  estimated_content_count: number
  confidence_score: number
}

export interface GeneratedContent {
  blog_title: string
  blog_intro: string
  blog_body: string
  blog_conclusion: string
  linkedin_post: string
  twitter_thread: string[]
  newsletter_subject: string
  newsletter_body: string
  landing_page_headline: string
  landing_page_subheadline: string
  landing_page_cta: string
  instagram_caption: string
  meta_title: string
  meta_description: string
  call_to_action: string
  confidence_score: number
}

export interface SEOOptimizedContent {
  optimized_blog: string
  optimized_linkedin: string
  optimized_newsletter: string
  optimized_meta_title: string
  optimized_meta_description: string
  optimized_keywords: string[]
  keyword_density: Record<string, number>
  heading_improvements: string[]
  seo_score: number
  readability_score: number
  improvement_summary: string
  confidence_score: number
}

export interface VisualBrief {
  hero_image_prompt: string
  linkedin_banner_prompt: string
  twitter_image_prompt: string
  blog_feature_image_prompt: string
  illustration_style: string
  photography_style: string
  color_palette: string[]
  typography: string
  layout_recommendations: string[]
  icon_style: string
  branding_guidelines: string
  visual_cta: string
  confidence_score: number
}

export interface PipelineContext {
  product_intelligence?: ProductIntelligence
  audience_strategy?: AudienceStrategy
  trend_research?: TrendResearch
  content_plan?: ContentPlan
  generated_content?: GeneratedContent
  seo_optimized_content?: SEOOptimizedContent
  visual_brief?: VisualBrief
}

export interface PipelineResponse {
  success: boolean
  stages: Record<string, StageResult>
  context: PipelineContext
  error: string | null
}

export type PipelineStatus = 'idle' | 'loading' | 'success' | 'error'

export class ApiError extends Error {
  readonly status?: number
  constructor(message: string, status?: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? ''

export async function runPipeline(
  productText: string,
  signal?: AbortSignal,
): Promise<PipelineResponse> {
  let response: Response

  try {
    response = await fetch(`${BASE_URL}/api/v1/pipeline/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ product_text: productText }),
      signal,
    })
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') throw err
    throw new ApiError('Network error — is the backend running?')
  }

  if (!response.ok) {
    let detail = `HTTP ${response.status}`
    try {
      const body = await response.json()
      detail = body?.detail ?? detail
    } catch {
      // ignore parse error
    }
    throw new ApiError(detail, response.status)
  }

  let data: unknown
  try {
    data = await response.json()
  } catch {
    throw new ApiError('Malformed response from server')
  }

  return data as PipelineResponse
}
