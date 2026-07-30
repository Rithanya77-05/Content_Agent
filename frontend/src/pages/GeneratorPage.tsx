import { useState, useCallback, useRef } from 'react'
import { runPipeline, ApiError } from '../api/pipeline'
import type { PipelineContext, PipelineResponse, PipelineStatus, StageResult } from '../api/pipeline'
import { ProductInput } from '../components/ProductInput'
import { PipelineProgress } from '../components/PipelineProgress'
import { ResultCard } from '../components/ResultCard'
import { Toast } from '../components/Toast'
import type { ToastType } from '../components/Toast'
import styles from './GeneratorPage.module.css'

type PipelineContextKey = keyof PipelineContext

const RESULT_SECTIONS: { key: PipelineContextKey; label: string }[] = [
  { key: 'product_intelligence', label: 'Product Intelligence' },
  { key: 'audience_strategy', label: 'Audience Strategy' },
  { key: 'trend_research', label: 'Trend Research' },
  { key: 'content_plan', label: 'Content Plan' },
  { key: 'generated_content', label: 'Generated Content' },
  { key: 'seo_optimized_content', label: 'SEO Optimized Content' },
  { key: 'visual_brief', label: 'Visual Brief' },
]

interface ToastState {
  message: string
  type: ToastType
}

export function GeneratorPage() {
  const [productText, setProductText] = useState('')
  const [status, setStatus] = useState<PipelineStatus>('idle')
  const [result, setResult] = useState<PipelineResponse | null>(null)
  const [toast, setToast] = useState<ToastState | null>(null)
  const abortRef = useRef<AbortController | null>(null)

  // Derived state for progress display
  const stages: Record<string, StageResult> = result?.stages ?? {}
  const pipelineSuccess: boolean | null =
    result !== null ? result.success : null
  const loading = status === 'loading'

  const showToast = useCallback((message: string, type: ToastType) => {
    setToast({ message, type })
  }, [])

  async function handleGenerate() {
    const text = productText.trim()
    if (!text) {
      showToast('Please enter a product description.', 'error')
      return
    }

    // Cancel any in-flight request
    abortRef.current?.abort()
    const controller = new AbortController()
    abortRef.current = controller

    setStatus('loading')
    setResult(null)

    try {
      const data = await runPipeline(text, controller.signal)
      setResult(data)
      setStatus(data.success ? 'success' : 'error')

      if (data.success) {
        showToast('Marketing package generated successfully!', 'success')
      } else {
        showToast(`Pipeline failed: ${data.error ?? 'Unknown error'}`, 'error')
      }
    } catch (err) {
      if (err instanceof DOMException && err.name === 'AbortError') return
      setStatus('error')
      const message =
        err instanceof ApiError
          ? err.message
          : 'Unexpected error — please try again.'
      showToast(message, 'error')
    }
  }

  const hasResults =
    result !== null && Object.keys(result.context).length > 0

  return (
    <div className={styles.page}>
      {/* Header */}
      <header className={styles.header}>
        <h1 className={styles.title}>Autonomous Content Studio</h1>
        <p className={styles.subtitle}>
          Generate a complete marketing package from a single product description.
        </p>
      </header>

      {/* Input */}
      <section className={styles.section}>
        <ProductInput
          value={productText}
          onChange={setProductText}
          onSubmit={handleGenerate}
          loading={loading}
        />
      </section>

      {/* Progress — shown once pipeline starts */}
      {(loading || result !== null) && (
        <section className={styles.section}>
          <PipelineProgress
            stages={stages}
            loading={loading}
            pipelineSuccess={pipelineSuccess}
            error={result?.error ?? null}
          />
        </section>
      )}

      {/* Results */}
      {hasResults && (
        <section className={styles.section}>
          <h2 className={styles.resultsHeading}>Results</h2>
          <div className={styles.results}>
            {RESULT_SECTIONS.filter(({ key }) => key in result!.context).map(
              ({ key, label }) => (
                <ResultCard
                  key={key}
                  title={label}
                  data={result!.context[key]}
                />
              ),
            )}
          </div>
        </section>
      )}

      {/* Toast */}
      {toast && (
        <div className={styles.toastContainer}>
          <Toast
            message={toast.message}
            type={toast.type}
            onDismiss={() => setToast(null)}
          />
        </div>
      )}
    </div>
  )
}
