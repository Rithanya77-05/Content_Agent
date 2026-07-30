import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  type AudienceStrategy,
  type ContentPlan,
  type GeneratedContent,
  type PipelineContext,
  type ProductIntelligence,
  type SEOOptimizedContent,
  type TrendResearch,
  type VisualBrief,
  runPipeline,
} from '../api/pipeline'
import { AgentStageCard } from '../components/AgentStageCard'
import { FinalPackagePanel } from '../components/FinalPackagePanel'
import { InputPanel } from '../components/InputPanel'
import { PipelineHeader } from '../components/PipelineHeader'
import { PipelineOverviewStrip } from '../components/PipelineOverviewStrip'

type StageStatus = 'idle' | 'active' | 'done' | 'error'

type Section = {
  title: string
  type: 'bullets' | 'chips' | 'table' | 'meter' | 'tabs' | 'paragraph'
  items?: string[]
  rows?: Array<{ label: string; value: string }>
  chips?: string[]
  value?: string
  score?: number
  note?: string
  tabs?: Array<{ label: string; body: string; count?: string }>
}

type AgentConfig = {
  id: string
  contextKey: string
  name: string
  subtitle: string
  idlePreview: string
}

const AGENT_STAGES: AgentConfig[] = [
  {
    id: 'content_understanding',
    contextKey: 'product_intelligence',
    name: 'Content Understanding Agent',
    subtitle: 'Extracts product features and the core value proposition.',
    idlePreview: 'Waiting to extract product features, value proposition, and target market.',
  },
  {
    id: 'audience_strategy',
    contextKey: 'audience_strategy',
    name: 'Audience Strategy Agent',
    subtitle: 'Maps the offer to audience needs and messaging angles.',
    idlePreview: 'Waiting to build audience personas and recommended tone.',
  },
  {
    id: 'trend_research',
    contextKey: 'trend_research',
    name: 'Trend Research Agent',
    subtitle: 'Pins the package to current cultural and search momentum.',
    idlePreview: 'Waiting to surface relevant trends, hashtags, and keywords.',
  },
  {
    id: 'content_planner',
    contextKey: 'content_plan',
    name: 'Content Planner Agent',
    subtitle: 'Turns insights into a campaign shape and publishing rhythm.',
    idlePreview: 'Waiting to outline campaign theme and posting schedule.',
  },
  {
    id: 'content_creator',
    contextKey: 'generated_content',
    name: 'Content Creator Agent',
    subtitle: 'Produces platform-ready copy for distribution.',
    idlePreview: 'Waiting to generate platform-ready posts and articles.',
  },
  {
    id: 'seo_optimizer',
    contextKey: 'seo_optimized_content',
    name: 'SEO Optimizer Agent',
    subtitle: 'Refines the package for discoverability and readability.',
    idlePreview: 'Waiting to score and optimize content for search.',
  },
  {
    id: 'visual_brief',
    contextKey: 'visual_brief',
    name: 'Visual Brief Agent',
    subtitle: 'Composes a designer-ready concept for the final package.',
    idlePreview: 'Waiting to produce a visual direction brief.',
  },
]

const IDLE_STATUSES: Map<string, StageStatus> = new Map(
  AGENT_STAGES.map((a) => [a.id, 'idle']),
)

// ---------------------------------------------------------------------------
// Context → Sections mappers
// All array accesses guarded with ?? [] to handle partial/missing backend data.
// ---------------------------------------------------------------------------

function sectionsForProductIntelligence(d: ProductIntelligence): Section[] {
  const features = d.key_features ?? []
  const benefits = d.benefits ?? []
  const useCases = d.use_cases ?? []
  const stack = d.technical_stack ?? []
  return [
    ...(features.length ? [{ title: 'Extracted Features', type: 'bullets' as const, items: features }] : []),
    ...(benefits.length ? [{ title: 'Benefits', type: 'bullets' as const, items: benefits }] : []),
    ...(d.short_description ? [{ title: 'Value Proposition', type: 'paragraph' as const, value: d.short_description }] : []),
    ...(d.target_problem ? [{ title: 'Target Problem', type: 'paragraph' as const, value: d.target_problem }] : []),
    ...(useCases.length ? [{ title: 'Use Cases', type: 'bullets' as const, items: useCases }] : []),
    ...(stack.length ? [{ title: 'Technical Stack', type: 'chips' as const, chips: stack }] : []),
  ]
}

function sectionsForAudienceStrategy(d: AudienceStrategy): Section[] {
  const personas = d.buyer_personas ?? []
  const painPoints = d.pain_points ?? []
  const motivations = d.motivations ?? []
  const platforms = d.preferred_platforms ?? []
  return [
    ...(personas.length ? [{ title: 'Personas', type: 'bullets' as const, items: personas }] : []),
    ...(d.primary_audience ? [{ title: 'Primary Audience', type: 'paragraph' as const, value: d.primary_audience }] : []),
    ...(painPoints.length ? [{ title: 'Pain Points', type: 'bullets' as const, items: painPoints }] : []),
    ...(motivations.length ? [{ title: 'Motivations', type: 'bullets' as const, items: motivations }] : []),
    ...(d.recommended_tone ? [{ title: 'Recommended Tone', type: 'paragraph' as const, value: d.recommended_tone }] : []),
    ...(d.messaging_angle ? [{ title: 'Messaging Angle', type: 'paragraph' as const, value: d.messaging_angle }] : []),
    ...(platforms.length ? [{ title: 'Preferred Platforms', type: 'chips' as const, chips: platforms }] : []),
  ]
}

function sectionsForTrendResearch(d: TrendResearch): Section[] {
  const topics = d.trending_topics ?? []
  const keywords = d.primary_keywords ?? []
  const hashtags = d.recommended_hashtags ?? []
  const opportunities = d.market_opportunities ?? []
  const trends = d.industry_trends ?? []
  return [
    ...(topics.length ? [{ title: 'Trending Topics', type: 'chips' as const, chips: topics }] : []),
    ...(keywords.length ? [{ title: 'Primary Keywords', type: 'chips' as const, chips: keywords }] : []),
    ...(hashtags.length ? [{ title: 'Suggested Hashtags', type: 'chips' as const, chips: hashtags }] : []),
    ...(opportunities.length ? [{ title: 'Market Opportunities', type: 'bullets' as const, items: opportunities }] : []),
    ...(trends.length ? [{ title: 'Industry Trends', type: 'bullets' as const, items: trends }] : []),
  ]
}

function sectionsForContentPlan(d: ContentPlan): Section[] {
  const pillars = d.content_pillars ?? []
  const platforms = d.recommended_platforms ?? []
  const outline = d.blog_outline ?? []
  const scheduleRows = platforms.map((p) => ({ label: p, value: d.posting_schedule || '—' }))
  return [
    ...(d.campaign_theme ? [{ title: 'Campaign Theme', type: 'paragraph' as const, value: d.campaign_theme }] : []),
    ...(d.storytelling_angle ? [{ title: 'Storytelling Angle', type: 'paragraph' as const, value: d.storytelling_angle }] : []),
    ...(pillars.length ? [{ title: 'Content Pillars', type: 'chips' as const, chips: pillars }] : []),
    ...(scheduleRows.length ? [{ title: 'Publishing Schedule', type: 'table' as const, rows: scheduleRows }] : []),
    ...(outline.length ? [{ title: 'Blog Outline', type: 'bullets' as const, items: outline }] : []),
    ...(d.hook_strategy ? [{ title: 'Hook Strategy', type: 'paragraph' as const, value: d.hook_strategy }] : []),
    ...(d.cta_strategy ? [{ title: 'CTA Strategy', type: 'paragraph' as const, value: d.cta_strategy }] : []),
  ]
}

function sectionsForGeneratedContent(d: GeneratedContent): Section[] {
  const thread = d.twitter_thread ?? []
  const blogParts = [d.blog_title, d.blog_intro, d.blog_body, d.blog_conclusion].filter(Boolean)

  const tabs = [
    d.linkedin_post
      ? { label: 'LinkedIn', body: d.linkedin_post, count: `${d.linkedin_post.length} chars` }
      : null,
    thread.length
      ? { label: 'X / Twitter', body: thread.join('\n\n'), count: `${thread.length} tweets` }
      : null,
    blogParts.length
      ? { label: 'Blog', body: blogParts.join('\n\n'), count: `${blogParts.join(' ').length} chars` }
      : null,
    d.newsletter_subject
      ? {
          label: 'Newsletter',
          body: `Subject: ${d.newsletter_subject}\n\n${d.newsletter_body ?? ''}`,
          count: `${(d.newsletter_body ?? '').length} chars`,
        }
      : null,
    d.instagram_caption
      ? { label: 'Instagram', body: d.instagram_caption, count: `${d.instagram_caption.length} chars` }
      : null,
  ].filter((t): t is { label: string; body: string; count: string } => t !== null)

  const landingRows = [
    d.landing_page_headline ? { label: 'Headline', value: d.landing_page_headline } : null,
    d.landing_page_subheadline ? { label: 'Subheadline', value: d.landing_page_subheadline } : null,
    d.landing_page_cta ? { label: 'CTA', value: d.landing_page_cta } : null,
  ].filter((r): r is { label: string; value: string } => r !== null)

  return [
    ...(tabs.length ? [{ title: 'Platform Copy', type: 'tabs' as const, tabs }] : []),
    ...(landingRows.length ? [{ title: 'Landing Page', type: 'table' as const, rows: landingRows }] : []),
  ]
}

function sectionsForSEO(d: SEOOptimizedContent): Section[] {
  const keywords = d.optimized_keywords ?? []
  const headings = d.heading_improvements ?? []
  const metaRows = [
    d.optimized_meta_title ? { label: 'Title Tag', value: d.optimized_meta_title } : null,
    d.optimized_meta_description ? { label: 'Meta Description', value: d.optimized_meta_description } : null,
  ].filter((r): r is { label: string; value: string } => r !== null)

  return [
    { title: 'SEO Score', type: 'meter', score: d.seo_score ?? 0, note: d.improvement_summary || undefined },
    { title: 'Readability Score', type: 'meter', score: d.readability_score ?? 0 },
    ...(keywords.length ? [{ title: 'Optimized Keywords', type: 'chips' as const, chips: keywords }] : []),
    ...(metaRows.length ? [{ title: 'Metadata', type: 'table' as const, rows: metaRows }] : []),
    ...(headings.length ? [{ title: 'Heading Improvements', type: 'bullets' as const, items: headings }] : []),
  ]
}

function sectionsForVisualBrief(d: VisualBrief): Section[] {
  const palette = d.color_palette ?? []
  const layout = d.layout_recommendations ?? []
  return [
    ...(d.hero_image_prompt ? [{ title: 'Hero Image Concept', type: 'paragraph' as const, value: d.hero_image_prompt }] : []),
    ...(d.illustration_style ? [{ title: 'Illustration Style', type: 'paragraph' as const, value: d.illustration_style }] : []),
    ...(palette.length ? [{ title: 'Color Palette', type: 'chips' as const, chips: palette }] : []),
    ...(d.typography ? [{ title: 'Typography', type: 'paragraph' as const, value: d.typography }] : []),
    ...(layout.length ? [{ title: 'Layout Recommendations', type: 'bullets' as const, items: layout }] : []),
    ...(d.branding_guidelines ? [{ title: 'Branding Guidelines', type: 'paragraph' as const, value: d.branding_guidelines }] : []),
  ]
}

// TODO: replace mock data with API call to each agent — see runPipeline() below
function buildSections(contextKey: string, context: PipelineContext): Section[] {
  switch (contextKey) {
    case 'product_intelligence':
      return context.product_intelligence ? sectionsForProductIntelligence(context.product_intelligence) : []
    case 'audience_strategy':
      return context.audience_strategy ? sectionsForAudienceStrategy(context.audience_strategy) : []
    case 'trend_research':
      return context.trend_research ? sectionsForTrendResearch(context.trend_research) : []
    case 'content_plan':
      return context.content_plan ? sectionsForContentPlan(context.content_plan) : []
    case 'generated_content':
      return context.generated_content ? sectionsForGeneratedContent(context.generated_content) : []
    case 'seo_optimized_content':
      return context.seo_optimized_content ? sectionsForSEO(context.seo_optimized_content) : []
    case 'visual_brief':
      return context.visual_brief ? sectionsForVisualBrief(context.visual_brief) : []
    default:
      return []
  }
}

// Safe preview: never crashes on undefined/empty fields, never produces "undefined…"
function previewFromContext(
  contextKey: string,
  context: PipelineContext,
  status: StageStatus,
  idlePreview: string,
): string {
  if (status === 'error') return 'Stage failed — see pipeline error above.'

  switch (contextKey) {
    case 'product_intelligence': {
      const desc = context.product_intelligence?.short_description
      return desc || idlePreview
    }
    case 'audience_strategy': {
      const vp = context.audience_strategy?.value_proposition
      return vp || idlePreview
    }
    case 'trend_research': {
      const topics = context.trend_research?.trending_topics ?? []
      const preview = topics.slice(0, 3).join(' · ')
      return preview || idlePreview
    }
    case 'content_plan': {
      const theme = context.content_plan?.campaign_theme
      return theme || idlePreview
    }
    case 'generated_content': {
      const post = context.generated_content?.linkedin_post
      if (!post) return idlePreview
      return post.length > 120 ? `${post.slice(0, 120)}…` : post
    }
    case 'seo_optimized_content': {
      const seo = context.seo_optimized_content
      if (!seo) return idlePreview
      return `SEO score ${seo.seo_score ?? 0}/100 · Readability ${seo.readability_score ?? 0}/100`
    }
    case 'visual_brief': {
      const prompt = context.visual_brief?.hero_image_prompt
      if (!prompt) return idlePreview
      return prompt.length > 120 ? `${prompt.slice(0, 120)}…` : prompt
    }
    default:
      return idlePreview
  }
}

// ---------------------------------------------------------------------------
// PipelineView
// ---------------------------------------------------------------------------

export function PipelineView() {
  const [description, setDescription] = useState('')
  const [tone, setTone] = useState('Confident')
  const [expandedStage, setExpandedStage] = useState<string | null>(null)
  const [stageStatuses, setStageStatuses] = useState<Map<string, StageStatus>>(
    () => new Map(IDLE_STATUSES),
  )
  const [context, setContext] = useState<PipelineContext>({})
  const [isRunning, setIsRunning] = useState(false)
  const [pipelineError, setPipelineError] = useState<string | null>(null)
  const abortRef = useRef<AbortController | null>(null)

  // Abort any in-flight request when the component unmounts
  useEffect(() => {
    return () => {
      abortRef.current?.abort()
    }
  }, [])

  const overviewStages = useMemo(
    () =>
      AGENT_STAGES.map((a) => ({
        id: a.id,
        label: a.name.replace(' Agent', ''),
        // overview strip only knows idle/active/done — map error → done visually
        status: (() => {
          const s = stageStatuses.get(a.id) ?? 'idle'
          return s === 'error' ? ('done' as const) : (s as 'idle' | 'active' | 'done')
        })(),
      })),
    [stageStatuses],
  )

  const handleRun = useCallback(async () => {
    if (!description.trim()) return

    // Abort any previous in-flight request
    abortRef.current?.abort()
    const controller = new AbortController()
    abortRef.current = controller

    // Reset all state in one batch before the async work begins
    setIsRunning(true)
    setPipelineError(null)
    setContext({})
    setExpandedStage(AGENT_STAGES[0].id)
    setStageStatuses(
      new Map([
        [AGENT_STAGES[0].id, 'active'],
        ...AGENT_STAGES.slice(1).map((a) => [a.id, 'idle'] as [string, StageStatus]),
      ]),
    )

    try {
      // TODO: replace mock data with API call to runPipeline (backend /api/v1/pipeline/run)
      const result = await runPipeline(description, controller.signal)

      // Guard: ignore response if this request was already aborted (race condition)
      if (controller.signal.aborted) return

      const finalStatuses = new Map<string, StageStatus>()
      let halted = false

      for (const agent of AGENT_STAGES) {
        if (halted) {
          finalStatuses.set(agent.id, 'idle')
          continue
        }
        const stageResult = result.stages[agent.id]
        if (!stageResult) {
          // Stage not present in response — backend halted before reaching it
          finalStatuses.set(agent.id, 'idle')
          halted = true
        } else if (!stageResult.success) {
          finalStatuses.set(agent.id, 'error')
          halted = true
        } else {
          finalStatuses.set(agent.id, 'done')
        }
      }

      setStageStatuses(finalStatuses)
      setContext(result.context)
      setExpandedStage(null)

      if (!result.success) {
        setPipelineError(result.error ?? 'Pipeline failed at an unknown stage.')
      }
    } catch (err) {
      // Swallow abort errors — user intentionally cancelled, no error to show
      if (err instanceof DOMException && err.name === 'AbortError') {
        setStageStatuses(new Map(IDLE_STATUSES))
        setExpandedStage(null)
        return
      }
      const msg = err instanceof Error ? err.message : 'An unexpected error occurred.'
      setPipelineError(msg)
      setStageStatuses(new Map(IDLE_STATUSES))
      setExpandedStage(null)
    } finally {
      // Only clear loading if this controller is still the current one
      // (i.e. a newer run hasn't already taken over)
      if (abortRef.current === controller) {
        setIsRunning(false)
      }
    }
  }, [description])

  const finalPosts = useMemo(() => {
    const gc = context.generated_content
    const seo = context.seo_optimized_content
    if (!gc) return []

    const thread = gc.twitter_thread ?? []
    const firstTweet = thread[0] ?? ''

    return [
      gc.linkedin_post
        ? {
            platform: 'LinkedIn',
            body: seo?.optimized_linkedin || gc.linkedin_post,
            count: `${(seo?.optimized_linkedin || gc.linkedin_post).length} chars`,
          }
        : null,
      thread.length && firstTweet
        ? { platform: 'X / Twitter', body: firstTweet, count: `${thread.length} tweets` }
        : null,
      gc.newsletter_subject
        ? {
            platform: 'Newsletter',
            body: `${gc.newsletter_subject} — ${(gc.newsletter_body ?? '').slice(0, 120)}…`,
            count: `${(gc.newsletter_body ?? '').length} chars`,
          }
        : null,
      gc.instagram_caption
        ? { platform: 'Instagram', body: gc.instagram_caption, count: `${gc.instagram_caption.length} chars` }
        : null,
    ].filter((p): p is { platform: string; body: string; count: string } => p !== null)
  }, [context])

  return (
    <div className="min-h-screen bg-[#F1F2ED] px-4 py-6 text-[#1B1F2B] sm:px-6 lg:px-8">
      <div className="mx-auto flex max-w-4xl flex-col gap-6">
        <PipelineHeader onRun={handleRun} loading={isRunning} />
        <InputPanel
          value={description}
          onChange={setDescription}
          onSubmit={handleRun}
          loading={isRunning}
          tone={tone}
          onToneChange={setTone}
        />
        <PipelineOverviewStrip stages={overviewStages} />

        {pipelineError && (
          <div
            role="alert"
            className="border border-[#B84A3E]/30 bg-[#B84A3E]/8 px-5 py-3 text-sm leading-6 text-[#B84A3E]"
          >
            <span className="font-mono text-[10px] font-semibold uppercase tracking-[0.28em] mr-3">
              Pipeline error
            </span>
            {pipelineError}
          </div>
        )}

        <div className="space-y-3">
          {AGENT_STAGES.map((agent, index) => {
            const status = stageStatuses.get(agent.id) ?? 'idle'
            const sections = buildSections(agent.contextKey, context)
            const preview = previewFromContext(agent.contextKey, context, status, agent.idlePreview)
            return (
              <AgentStageCard
                key={agent.id}
                number={index + 1}
                name={agent.name}
                subtitle={agent.subtitle}
                status={status}
                expanded={expandedStage === agent.id}
                onToggle={() =>
                  setExpandedStage((cur) => (cur === agent.id ? null : agent.id))
                }
                sections={sections}
                preview={preview}
              />
            )
          })}
        </div>

        {finalPosts.length > 0 && <FinalPackagePanel posts={finalPosts} />}
      </div>
    </div>
  )
}
