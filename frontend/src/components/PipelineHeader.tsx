interface PipelineHeaderProps {
  title?: string
  subtitle?: string
  onRun?: () => void
  loading?: boolean
}

export function PipelineHeader({
  title = 'Autonomous Content Studio',
  subtitle = 'Generate a complete marketing package from a single product description.',
  onRun,
  loading = false,
}: PipelineHeaderProps) {
  return (
    <header className="border border-[#DCDFE3] bg-white px-6 py-8 sm:px-8 lg:px-10">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div className="space-y-3">
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center border border-[#1B1F2B]/20 text-[11px] font-semibold uppercase tracking-[0.3em] text-[#1B1F2B] font-mono">
              AC
            </div>
            <p className="text-[11px] font-medium uppercase tracking-[0.35em] text-[#6B7280] font-mono">
              Print Studio Edition
            </p>
          </div>
          <div>
            <h1 className="font-serif text-3xl sm:text-4xl text-[#1B1F2B]">{title}</h1>
            <p className="mt-2 max-w-2xl text-sm leading-7 text-[#6B7280]">{subtitle}</p>
          </div>
        </div>
        {onRun && (
          <button
            type="button"
            onClick={onRun}
            disabled={loading}
            className="inline-flex items-center justify-center border border-[#B8862E] bg-[#B8862E] px-5 py-3 text-sm font-semibold uppercase tracking-[0.24em] text-[#1B1F2B] font-mono transition hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-70"
          >
            {loading ? 'Running…' : 'Run Pipeline'}
          </button>
        )}
      </div>
    </header>
  )
}
