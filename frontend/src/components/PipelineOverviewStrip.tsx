type StageStatus = 'idle' | 'active' | 'done'

interface PipelineOverviewStripProps {
  stages: Array<{ id: string; label: string; status: StageStatus }>
}

// Full literal class strings required for Tailwind v4 JIT static analysis
const DOT_CLASS: Record<StageStatus, string> = {
  active: 'bg-[#3E63C2] animate-pulse-dot',
  done: 'bg-[#3F7A54]',
  idle: 'bg-[#9AA0AB]',
}

export function PipelineOverviewStrip({ stages }: PipelineOverviewStripProps) {
  return (
    <section className="overflow-x-auto border border-[#DCDFE3] bg-white px-4 py-3 sm:px-6">
      <div className="flex min-w-max items-center gap-2">
        {stages.map((stage, i) => (
          <div key={stage.id} className="flex items-center gap-2">
            <div className="flex items-center gap-2 border border-[#DCDFE3] bg-[#F6F7F3] px-3 py-1.5">
              <span className={`h-2 w-2 rounded-full shrink-0 ${DOT_CLASS[stage.status]}`} />
              <span className="text-[10px] font-semibold uppercase tracking-[0.26em] text-[#6B7280] font-mono whitespace-nowrap">
                {stage.label}
              </span>
            </div>
            {i < stages.length - 1 && (
              <span className="text-[#DCDFE3] text-xs select-none" aria-hidden="true">→</span>
            )}
          </div>
        ))}
      </div>
    </section>
  )
}
