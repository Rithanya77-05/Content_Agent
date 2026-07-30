import { useRef } from 'react'
import styles from './ProductInput.module.css'

interface Props {
  value: string
  onChange: (v: string) => void
  onSubmit: () => void
  loading: boolean
}

const MAX = 4000

export function ProductInput({ value, onChange, onSubmit, loading }: Props) {
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  function handleKey(e: React.KeyboardEvent) {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
      e.preventDefault()
      if (!loading && value.trim()) onSubmit()
    }
  }

  return (
    <div className={styles.wrapper}>
      <label className={styles.label} htmlFor="product-input">
        Product Description
      </label>
      <div className={styles.textareaWrapper}>
        <textarea
          id="product-input"
          ref={textareaRef}
          className={styles.textarea}
          placeholder="Describe your product..."
          value={value}
          onChange={(e) => onChange(e.target.value.slice(0, MAX))}
          onKeyDown={handleKey}
          disabled={loading}
          rows={6}
          aria-describedby="char-count"
        />
        <span id="char-count" className={styles.counter}>
          {value.length} / {MAX}
        </span>
      </div>
      <button
        className={styles.button}
        onClick={onSubmit}
        disabled={loading || !value.trim()}
        type="button"
        aria-busy={loading}
      >
        {loading ? (
          <>
            <span className={styles.spinner} aria-hidden="true" />
            Generating…
          </>
        ) : (
          'Generate Marketing Package'
        )}
      </button>
      <p className={styles.hint}>Tip: Press Ctrl+Enter to generate</p>
    </div>
  )
}
