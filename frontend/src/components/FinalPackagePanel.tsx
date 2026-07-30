interface FinalPackagePanelProps {
  posts: Array<{ platform: string; body: string; count: string }>
}

export function FinalPackagePanel({ posts }: FinalPackagePanelProps) {
  if (posts.length === 0) return null

  return (
    <section className="border border-[#DCDFE3] bg-white px-6 py-6 sm:px-8">
      <div className="flex flex-col gap-3 border-b border-[#DCDFE3] pb-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.32em] text-[#6B7280] font-mono">
            Ready to publish
          </p>
          <h3 className="mt-2 font-serif text-2xl text-[#1B1F2B]">Final package summary</h3>
        </div>
        <p className="max-w-sm text-sm leading-7 text-[#6B7280]">
          Publish-ready content from the creator and SEO agents.
        </p>
      </div>

      <div className="mt-5 space-y-3">
        {posts.map((post) => (
          <article key={post.platform} className="border border-[#DCDFE3] bg-[#F6F7F3] p-4">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
              <div className="flex-1 min-w-0">
                <p className="text-[10px] font-semibold uppercase tracking-[0.3em] text-[#6B7280] font-mono">
                  {post.platform}
                </p>
                <p className="mt-2 text-sm leading-7 text-[#1B1F2B] whitespace-pre-wrap">{post.body}</p>
              </div>
              <span className="text-[10px] font-semibold uppercase tracking-[0.28em] text-[#9AA0AB] font-mono shrink-0 sm:pl-4 sm:pt-0.5">
                {post.count}
              </span>
            </div>
          </article>
        ))}
      </div>
    </section>
  )
}
