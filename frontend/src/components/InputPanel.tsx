interface InputPanelProps {
  value: string
  onChange: (value: string) => void
  onSubmit: () => void
  loading: boolean
  tone: string
  onToneChange: (tone: string) => void
}

const TONES = ['Confident', 'Playful', 'Technical']

export function InputPanel({ value, onChange, onSubmit, loading, tone, onToneChange }: InputPanelProps) {
  return (
    <section className="border border-[#DCDFE3] bg-white px-6 py-6 sm:px-8">
      <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
        <div className="flex-1 space-y-3">
          <div className="flex items-center justify-between">
            <label
              htmlFor="product-description"
              className="text-[10px] font-semibold uppercase tracking-[0.32em] text-[#6B7280] font-mono"
            >
              Product / service description
            </label>
            <span className="text-[10px] font-medium uppercase tracking-[0.28em] text-[#9AA0AB] font-mono">
              {value.length}/4000
            </span>
          </div>
          <textarea
            id="product-description"
            rows={6}
            maxLength={4000}
            value={value}
            onChange={(e) => onChange(e.target.value)}
            placeholder="Describe the product, audience promise, and any differentiators."
            className="w-full resize-none border border-[#DCDFE3] bg-[#F6F7F3] p-4 text-sm leading-7 text-[#1B1F2B] outline-none transition focus:border-[#B8862E] font-sans"
          />
        </div>

        <div className="w-full max-w-xs space-y-4">
          <div className="space-y-2">
            <p className="text-[10px] font-semibold uppercase tracking-[0.32em] text-[#6B7280] font-mono">
              Tone
            </p>
            <div className="flex flex-wrap gap-2">
              {TONES.map((option) => {
                const active = tone === option
                return (
                  <button
                    key={option}
                    type="button"
                    onClick={() => onToneChange(option)}
                    className={`border px-3 py-1.5 text-[11px] font-semibold uppercase tracking-[0.24em] font-mono transition ${
                      active
                        ? 'border-[#B8862E] bg-[#B8862E]/10 text-[#B8862E]'
                        : 'border-[#DCDFE3] bg-white text-[#6B7280] hover:border-[#B8862E] hover:text-[#B8862E]'
                    }`}
                  >
                    {option}
                  </button>
                )
              })}
            </div>
          </div>

          <button
            type="button"
            onClick={onSubmit}
            disabled={loading || !value.trim()}
            className="inline-flex w-full items-center justify-center border border-[#B8862E] bg-[#B8862E] px-5 py-3 text-sm font-semibold uppercase tracking-[0.24em] text-[#1B1F2B] font-mono transition hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading ? 'Generating…' : 'Generate Package'}
          </button>
        </div>
      </div>
    </section>
  )
}
