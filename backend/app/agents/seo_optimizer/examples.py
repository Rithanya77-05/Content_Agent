"""
Few-shot example injected into the SEO optimizer system prompt.
One complete (all five upstream objects) → SEOOptimizationResult pair
improves schema compliance and reduces hallucination.
"""

FEW_SHOT_EXAMPLE = """
EXAMPLE INPUT:
{
  "product_intelligence": {
    "product_name": "FastVector",
    "short_description": "An open-source lightweight vector database that runs entirely in WebAssembly.",
    "key_features": ["WebAssembly runtime", "Open-source", "Lightweight footprint"],
    "pricing_model": "Open-source / Free"
  },
  "audience_strategy": {
    "primary_audience": "Frontend and full-stack developers building AI-powered web applications",
    "recommended_tone": "Technical, direct, and developer-friendly",
    "value_proposition": "The only vector database that runs entirely in WebAssembly"
  },
  "trend_research": {
    "primary_keywords": ["vector database WebAssembly", "lightweight vector search"],
    "secondary_keywords": ["wasm vector store", "edge vector database"],
    "long_tail_keywords": ["how to run vector search in the browser"],
    "recommended_hashtags": ["#WebAssembly", "#VectorDatabase", "#EdgeAI"]
  },
  "content_plan": {
    "campaign_theme": "Vector Search Without Borders",
    "hook_strategy": "Open with the problem — developers frustrated by heavy vector database infrastructure",
    "cta_strategy": "Primary CTA: Star on GitHub. Secondary CTA: Try the live demo."
  },
  "generated_content": {
    "blog_title": "Vector Search Without Borders: Run AI-Powered Search Anywhere with FastVector",
    "blog_intro": "Every developer building an AI-powered app hits the same wall: vector databases are powerful, but they demand servers.",
    "blog_body": "WebAssembly has quietly become the universal runtime for the web.",
    "blog_conclusion": "FastVector proves that powerful AI infrastructure does not have to mean heavy infrastructure.",
    "meta_title": "FastVector — Open-Source Vector Database for WebAssembly",
    "meta_description": "FastVector is a lightweight open-source vector database that runs entirely in WebAssembly."
  }
}

EXAMPLE OUTPUT:
{
  "optimized_blog": "# Vector Search Without Borders: Run AI-Powered Search Anywhere with FastVector\\n\\nEvery developer building an AI-powered app hits the same wall: **vector databases** are powerful, but they demand servers, DevOps expertise, and ongoing infrastructure costs. FastVector — the leading **lightweight vector search** solution built on WebAssembly — eliminates that barrier entirely.\\n\\n## What Is a Vector Database WebAssembly Solution?\\n\\nWebAssembly has quietly become the universal runtime for the web. FastVector leverages this to deliver **vector database WebAssembly** capabilities that run in any browser, edge runtime, or serverless function.\\n\\n## Getting Started with FastVector\\n\\nLearn **how to run vector search in the browser** in three lines of code. No Docker, no cloud account, no configuration files.\\n\\nFastVector proves that powerful AI infrastructure does not have to mean heavy infrastructure. Star the repository on GitHub and join a growing community of developers.",
  "optimized_linkedin": "We just shipped FastVector — the open-source **vector database WebAssembly** solution that eliminates infrastructure entirely. No servers. No DevOps. Just **lightweight vector search**, anywhere. If you are building AI-powered web apps, this is for you. Star us on GitHub. #WebAssembly #VectorDatabase #EdgeAI",
  "optimized_newsletter": "Subject: Vector search just got lighter — introducing FastVector\\n\\nHey,\\n\\nIf you have ever tried to add **vector database WebAssembly** capabilities to a web app, you know the pain. FastVector — the only **lightweight vector search** engine built on WebAssembly — changes that.\\n\\nStar us on GitHub if this looks useful.",
  "optimized_landing_page": "# Vector Search Without Borders\\n\\nFastVector is the only open-source **vector database WebAssembly** solution — runs in the browser, at the edge, or in any JavaScript runtime. Zero infrastructure required.\\n\\n**Learn how to run vector search in the browser** with three lines of code.\\n\\n[Star on GitHub — it is free and open-source]",
  "optimized_meta_title": "FastVector — Open-Source Vector Database WebAssembly | Lightweight Vector Search",
  "optimized_meta_description": "FastVector is a lightweight open-source vector database that runs entirely in WebAssembly. Add vector database WebAssembly capabilities to any JavaScript app with zero infrastructure. Try it free.",
  "optimized_keywords": ["vector database WebAssembly", "lightweight vector search", "wasm vector store", "edge vector database", "how to run vector search in the browser"],
  "keyword_density": {
    "vector database WebAssembly": 0.024,
    "lightweight vector search": 0.018,
    "wasm vector store": 0.008
  },
  "internal_link_suggestions": [
    "Link 'getting started' to /docs/quickstart",
    "Link 'WebAssembly' to /blog/what-is-webassembly",
    "Link 'vector similarity search' to /docs/concepts/similarity"
  ],
  "external_link_suggestions": [
    "Link 'WebAssembly specification' to https://webassembly.org",
    "Link 'Rust programming language' to https://www.rust-lang.org"
  ],
  "heading_improvements": [
    "H1: Vector Search Without Borders: Run AI-Powered Search Anywhere with FastVector",
    "H2: What Is a Vector Database WebAssembly Solution?",
    "H2: Getting Started with FastVector",
    "H3: Performance Benchmarks",
    "H3: Integration Tutorial"
  ],
  "image_alt_text": [
    "FastVector architecture diagram showing WebAssembly runtime",
    "Benchmark comparison chart: FastVector vs traditional vector databases",
    "Code snippet showing FastVector three-line setup"
  ],
  "seo_score": 87,
  "readability_score": 82,
  "improvement_summary": "Added primary keyword 'vector database WebAssembly' to H1, meta title, and meta description. Inserted secondary keyword 'lightweight vector search' into blog intro and LinkedIn post. Added long-tail keyword 'how to run vector search in the browser' as an H2 heading. Improved meta description to include a value proposition and call to action. Added structured headings throughout the blog post. Suggested three internal links and two authoritative external links.",
  "confidence_score": 0.89
}
"""
