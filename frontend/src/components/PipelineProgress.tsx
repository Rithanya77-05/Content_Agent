import type { StageResult } from '../api/pipeline'
import styles from './PipelineProgress.module.css'

const STAGE_LABELS: Record<string, string> = {
  content_understanding: 'Content Understanding',
  audience_strategy: 'Audience Strategy',
  trend_research: 'Trend Research',
  content_planner: 'Content Planner',
  content_creator: 'Content Creator',
  seo_optimizer: 'SEO Optimizer',
  visual_brief: 'Visual Brief',
}

const STAGE_ORDER = Object.keys(STAGE_LABELS)

type StageStatus = 'pending' | 'running' | 'success' | 'failed'

function getStatus(
  name: string,
  stages: Record<string, StageResult>,
  loading: boolean,
  pipelineSuccess: boolean | null,
): StageStatus {
  if (name in stages) {
    return stages[name].success ? 'success' : 'failed'
  }
  if (!loading && pipelineSuccess === null) return 'pending'

  // Determine which stage is currently running
  const completedNames = Object.keys(stages)
  const nextIdx = STAGE_ORDER.findIndex((s) => !completedNames.includes(s))
  const thisIdx = STAGE_ORDER.indexOf(name)

  if (loading && thisIdx === nextIdx) return 'running'
  return 'pending'
}

const STATUS_ICON: Record<StageStatus, string> = {
  pending: '○',
  running: '◌',
  success: '✓',
  failed: '✗',
}

interface Props {
  stages: Record<string, StageResult>
  loading: boolean
  pipelineSuccess: boolean | null
  error: string | null
}

export function PipelineProgress({ stages, loading, pipelineSuccess, error }: Props) {
  return (
    <div className={styles.wrapper}>
      <h2 className={styles.heading}>Pipeline Progress</h2>
      <ol className={styles.list}>
        {STAGE_ORDER.map((name) => {
          const status = getStatus(name, stages, loading, pipelineSuccess)
          const stageError = stages[name]?.error
          const execTime = stages[name]?.execution_time

          return (
            <li key={name} className={`${styles.item} ${styles[status]}`}>
              <span className={styles.icon} aria-label={status}>
                {status === 'running' ? (
                  <span className={styles.spinner} aria-hidden="true" />
                ) : (
                  STATUS_ICON[status]
                )}
              </span>
              <span className={styles.label}>{STAGE_LABELS[name]}</span>
              {execTime !== undefined && (
                <span className={styles.time}>{execTime.toFixed(2)}s</span>
              )}
              {stageError && (
                <span className={styles.stageError}>{stageError}</span>
              )}
            </li>
          )
        })}
      </ol>
      {!loading && pipelineSuccess === false && error && (
        <div className={styles.errorBanner} role="alert">
          <strong>Pipeline failed:</strong> {error}
        </div>
      )}
    </div>
  )
}
