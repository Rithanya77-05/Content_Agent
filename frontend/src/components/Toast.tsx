import { useEffect } from 'react'
import styles from './Toast.module.css'

export type ToastType = 'success' | 'error' | 'info'

interface Props {
  message: string
  type: ToastType
  onDismiss: () => void
  duration?: number
}

export function Toast({ message, type, onDismiss, duration = 4000 }: Props) {
  useEffect(() => {
    const t = setTimeout(onDismiss, duration)
    return () => clearTimeout(t)
  }, [onDismiss, duration])

  return (
    <div className={`${styles.toast} ${styles[type]}`} role="status" aria-live="polite">
      <span className={styles.message}>{message}</span>
      <button className={styles.close} onClick={onDismiss} type="button" aria-label="Dismiss">
        ×
      </button>
    </div>
  )
}
