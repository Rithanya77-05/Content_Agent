import { useEffect, useState } from 'react'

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

interface AgentStageCardProps {
  number: number
  name: string
  subtitle: string
  status: StageStatus
  expanded: boolean
  onToggle: () => void
  sections: Section[]
  preview: string
}

// Full literal class strings — Tailwind v4 JIT requires complete class names,
// not dynamically constructed strings.
const STATUS_DOT: Record<StageStatus, string> = {
  active: 'bg-[#3E63C2] animate-pulse-dot',
  done: 'bg-[#3F7A54]',
  error: 'bg-[#B84A3E]',
  idle: 'bg-[#9AA0AB]',
}

const CARD_ACCENT: Record<StageStatus, string> = {
  active: 'border border-[#DCDFE3] border-l-4 border-l-[#3E63C2]',
  done: 'border border-[#DCDFE3] border-l-4 border-l-[#3F7A54]',
  error: 'border border-[#DCDFE3] border-l-4 border-l-[#B84A3E]',
  idle: 'border border-[#DCDFE3]',
}

export function AgentStageCard({
  number,
  name,
  subtitle,
  status,
  expanded,
  onToggle,
  sections,
  preview,
}: AgentStageCardProps) {
  const [activeTab, setActiveTab] = useState(0)

  // Reset tab index when sections change (e.g. second pipeline run may have
  // fewer tabs, which would leave activeTab out of bounds).
  useEffect(() => {
    setActiveTab(0)
  }, [sections])

  const effectiveExpanded = status === 'active' || expanded

  // Clamp activeTab defensively at render time
  const tabSection = sections.find((s) => s.type === 'tabs')
  const tabCount = tabSection?.tabs?.length ?? 0
  const safeTab = tabCount > 0 ? Math.min(activeTab, tabCount - 1) : 0

  return (
    <article className={`bg-white transition-all ${CARD_ACCENT[status]}`}>
      <button
        type="button"
        onClick={onToggle}
        className="flex w-full items-start justify-between gap-4 px-5 py-4 text-left sm:px-6"
      >
        <div className="flex min-w-0 items-start gap-3">
          <div className="flex h-7 w-7 shrink-0 items-center justify-center border border-[#DCDFE3] bg-[#F6F7F3] text-[10px] font-semibold uppercase tracking-[0.24em] text-[#6B7280] font-mono">
            {String(number).padStart(2, '0')}
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="text-[10px] font-semibold uppercase tracking-[0.32em] text-[#6B7280] font-mono">
                {name}
              </span>
              <span className={`h-2 w-2 rounded-full shrink-0 ${STATUS_DOT[status]}`} />
            </div>
            <p className="mt-1 text-sm leading-6 text-[#1B1F2B]">{subtitle}</p>
          </div>
        </div>
        <span className="shrink-0 text-[10px] font-semibold uppercase tracking-[0.25em] text-[#6B7280] font-mono pt-0.5">
          {effectiveExpanded ? '↑ Collapse' : '↓ Expand'}
        </span>
      </button>

      <div
        className={`grid transition-all duration-300 ease-in-out ${
          effectiveExpanded ? 'grid-rows-[1fr]' : 'grid-rows-[0fr]'
        }`}
      >
        <div className="overflow-hidden">
          <div className="border-t border-[#DCDFE3] px-5 py-4 sm:px-6">
            <p className="text-sm leading-7 text-[#6B7280] italic">{preview}</p>

            {effectiveExpanded && sections.length > 0 && (
              <div className="mt-5 space-y-5">
                {sections.map((section) => (
                  <div key={section.title}>
                    <p className="text-[10px] font-semibold uppercase tracking-[0.3em] text-[#6B7280] font-mono mb-3">
                      {section.title}
                    </p>

                    {section.type === 'bullets' && (
                      <ul className="space-y-1.5 pl-4 text-sm leading-7">
                        {(section.items ?? []).map((item) => (
                          <li key={item} className="list-disc text-[#6B7280] marker:text-[#B8862E]">
                            <span className="text-[#1B1F2B]">{item}</span>
                          </li>
                        ))}
                      </ul>
                    )}

                    {section.type === 'chips' && (
                      <div className="flex flex-wrap gap-2">
                        {(section.chips ?? []).map((chip) => (
                          <span
                            key={chip}
                            className="border border-[#DCDFE3] bg-[#F6F7F3] px-3 py-1 text-[11px] font-medium uppercase tracking-[0.2em] text-[#6B7280] font-mono"
                          >
                            {chip}
                          </span>
                        ))}
                      </div>
                    )}

                    {section.type === 'table' && (
                      <div className="divide-y divide-[#DCDFE3] border border-[#DCDFE3] bg-[#F6F7F3]">
                        {(section.rows ?? []).map((row) => (
                          <div
                            key={row.label}
                            className="flex items-start justify-between gap-4 px-4 py-3 text-sm"
                          >
                            <span className="text-[#6B7280] font-mono text-[11px] uppercase tracking-[0.2em] shrink-0 pt-0.5">
                              {row.label}
                            </span>
                            <span className="text-[#1B1F2B] text-right">{row.value}</span>
                          </div>
                        ))}
                      </div>
                    )}

                    {section.type === 'meter' && (
                      <div>
                        <div className="flex items-center justify-between text-sm mb-2">
                          <span className="text-[#6B7280]">Score</span>
                          <span className="font-semibold text-[#1B1F2B] font-mono">
                            {section.score ?? 0}/100
                          </span>
                        </div>
                        <div className="h-1.5 bg-[#DCDFE3]">
                          <div
                            className="h-1.5 bg-[#B8862E] transition-all duration-700"
                            style={{ width: `${Math.min(Math.max(section.score ?? 0, 0), 100)}%` }}
                          />
                        </div>
                        {section.note ? (
                          <p className="mt-3 text-sm leading-7 text-[#1B1F2B]">{section.note}</p>
                        ) : null}
                      </div>
                    )}

                    {section.type === 'tabs' && (() => {
                      const tabs = section.tabs ?? []
                      if (tabs.length === 0) return null
                      const currentTab = tabs[safeTab]
                      return (
                        <div>
                          <div className="flex border-b border-[#DCDFE3]">
                            {tabs.map((tab, i) => (
                              <button
                                key={tab.label}
                                type="button"
                                onClick={() => setActiveTab(i)}
                                className={`px-4 py-2 text-[11px] font-semibold uppercase tracking-[0.2em] font-mono border-b-2 -mb-px transition-colors ${
                                  safeTab === i
                                    ? 'border-[#B8862E] text-[#B8862E]'
                                    : 'border-transparent text-[#6B7280] hover:text-[#1B1F2B]'
                                }`}
                              >
                                {tab.label}
                              </button>
                            ))}
                          </div>
                          {currentTab && (
                            <div className="border border-t-0 border-[#DCDFE3] bg-[#F6F7F3] p-4">
                              {currentTab.count && (
                                <span className="text-[10px] font-semibold uppercase tracking-[0.25em] text-[#6B7280] font-mono block mb-2">
                                  {currentTab.count}
                                </span>
                              )}
                              <p className="text-sm leading-7 text-[#1B1F2B] whitespace-pre-wrap">
                                {currentTab.body}
                              </p>
                            </div>
                          )}
                        </div>
                      )
                    })()}

                    {section.type === 'paragraph' && section.value && (
                      <p className="text-sm leading-7 text-[#1B1F2B]">{section.value}</p>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </article>
  )
}
