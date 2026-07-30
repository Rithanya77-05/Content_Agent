import { useState } from 'react'
import styles from './ResultCard.module.css'

interface Props {
  title: string
  data: unknown
}

function renderValue(data: unknown): React.ReactNode {
  if (data === null || data === undefined) return <span className={styles.null}>—</span>

  if (typeof data === 'string') {
    // Multi-line strings get a pre block
    if (data.includes('\n') || data.length > 120) {
      return <pre className={styles.pre}>{data}</pre>
    }
    return <span className={styles.string}>{data}</span>
  }

  if (typeof data === 'number' || typeof data === 'boolean') {
    return <span className={styles.primitive}>{String(data)}</span>
  }

  if (Array.isArray(data)) {
    if (data.length === 0) return <span className={styles.null}>[]</span>
    return (
      <ul className={styles.list}>
        {data.map((item, i) => (
          <li key={i}>{renderValue(item)}</li>
        ))}
      </ul>
    )
  }

  if (typeof data === 'object') {
    return (
      <dl className={styles.dl}>
        {Object.entries(data as Record<string, unknown>).map(([k, v]) => (
          <div key={k} className={styles.row}>
            <dt className={styles.key}>{k.replace(/_/g, ' ')}</dt>
            <dd className={styles.val}>{renderValue(v)}</dd>
          </div>
        ))}
      </dl>
    )
  }

  return <span>{String(data)}</span>
}

export function ResultCard({ title, data }: Props) {
  const [expanded, setExpanded] = useState(true)
  const [copied, setCopied] = useState(false)

  function handleCopy() {
    navigator.clipboard.writeText(JSON.stringify(data, null, 2)).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    })
  }

  return (
    <div className={styles.card}>
      <div className={styles.header}>
        <button
          className={styles.toggle}
          onClick={() => setExpanded((e) => !e)}
          aria-expanded={expanded}
          type="button"
        >
          <span className={`${styles.chevron} ${expanded ? styles.open : ''}`}>▶</span>
          <span className={styles.title}>{title}</span>
        </button>
        <button
          className={styles.copy}
          onClick={handleCopy}
          type="button"
          title="Copy JSON"
          aria-label={`Copy ${title} as JSON`}
        >
          {copied ? '✓ Copied' : 'Copy JSON'}
        </button>
      </div>
      {expanded && (
        <div className={styles.body}>
          {renderValue(data)}
        </div>
      )}
    </div>
  )
}
