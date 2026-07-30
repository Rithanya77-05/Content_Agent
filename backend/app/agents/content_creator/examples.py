"""
Few-shot example injected into the content creator system prompt.
One complete (all four upstream objects) → ContentCreatorResult pair
improves schema compliance and reduces hallucination.
"""

FEW_SHOT_EXAMPLE = """
EXAMPLE INPUT:
{
  "product_intelligence": {
    "product_name": "FastVector",
    "short_description": "An open-source lightweight vector database that runs entirely in WebAssembly.",
    "target_problem": "Existing vector databases require heavy infrastructure.",
    "key_features": ["WebAssembly runtime", "Open-source", "Lightweight footprint"],
    "pricing_model": "Open-source / Free"
  },
  "audience_strategy": {
    "primary_audience": "Frontend and full-stack developers building AI-powered web applications",
    "recommended_tone": "Technical, direct, and developer-friendly",
    "messaging_angle": "Run vector search anywhere with zero infrastructure",
    "value_proposition": "The only vector database that runs entirely in WebAssembly",
    "call_to_action_style": "Star on GitHub"
  },
  "trend_research": {
    "primary_keywords": ["vector database WebAssembly", "lightweight vector search"],
    "recommended_hashtags": ["#WebAssembly", "#VectorDatabase", "#EdgeAI"]
  },
  "content_plan": {
    "campaign_theme": "Vector Search Without Borders",
    "storytelling_angle": "Remove the last infrastructure barrier to in-browser AI",
    "hook_strategy": "Open with the problem — developers frustrated by heavy vector database infrastructure",
    "cta_strategy": "Primary CTA: Star on GitHub. Secondary CTA: Try the live demo.",
    "blog_outline": ["Introduction: The infrastructure problem", "What is WebAssembly", "FastVector architecture", "Tutorial", "Benchmarks", "Conclusion"],
    "newsletter_outline": ["Hook", "Product spotlight", "Tutorial teaser", "CTA"]
  }
}

EXAMPLE OUTPUT:
{
  "blog_title": "Vector Search Without Borders: Run AI-Powered Search Anywhere with FastVector",
  "blog_intro": "Every developer building an AI-powered app hits the same wall: vector databases are powerful, but they demand servers, DevOps expertise, and ongoing infrastructure costs. What if you could run vector search directly in the browser, at the edge, or in a serverless function — with zero infrastructure? That is exactly what FastVector delivers.",
  "blog_body": "WebAssembly has quietly become the universal runtime for the web. By compiling to a compact binary format that runs in any modern browser or JavaScript runtime, WebAssembly removes the native dependency problem entirely. FastVector is built on this foundation. Its core is written in Rust and compiled to WebAssembly, giving you a fully functional vector database that weighs in at a fraction of traditional solutions. Getting started takes three lines of code. Import the package, create an index, and start inserting vectors. No Docker, no cloud account, no configuration files.",
  "blog_conclusion": "FastVector proves that powerful AI infrastructure does not have to mean heavy infrastructure. If you are building semantic search, recommendation engines, or any AI feature that needs vector similarity, give FastVector a try. Star the repository on GitHub and join a growing community of developers who believe vector search should run everywhere.",
  "linkedin_post": "We just shipped FastVector — an open-source vector database that runs entirely in WebAssembly. No servers. No DevOps. Just vector search, anywhere. If you are building AI-powered web apps and tired of spinning up infrastructure for a single feature, this is for you. Check it out and star us on GitHub. #WebAssembly #VectorDatabase #EdgeAI",
  "twitter_thread": [
    "1/ We built a vector database that runs entirely in WebAssembly. No servers. No cloud. Just vector search, anywhere. Here is why that matters 🧵",
    "2/ Every vector database today assumes you have a server. Pinecone, Weaviate, Qdrant — all require infrastructure. FastVector does not.",
    "3/ FastVector compiles to WebAssembly. That means it runs in your browser, in Node.js, in Deno, in Cloudflare Workers — anywhere JS runs.",
    "4/ The API is three lines. Import, create index, insert vectors. Semantic search in your React app with zero backend.",
    "5/ It is open-source and free. Star us on GitHub and try it this weekend. Link in bio. #WebAssembly #VectorDatabase #EdgeAI"
  ],
  "newsletter_subject": "Vector search just got lighter — introducing FastVector",
  "newsletter_body": "Hey,\\n\\nIf you have ever tried to add semantic search to a web app, you know the pain: spin up a vector database, manage the infrastructure, pay the cloud bill. It adds up fast.\\n\\nThis week we want to introduce you to FastVector — an open-source vector database that runs entirely in WebAssembly. That means it runs in the browser, at the edge, in serverless functions — anywhere JavaScript runs.\\n\\nNo servers. No DevOps. Just vector search.\\n\\nWe wrote a full tutorial showing how to add semantic search to a React app in under 30 minutes. Check it out at the link below.\\n\\nStar us on GitHub if this looks useful — it helps more developers find the project.\\n\\nUntil next week,\\nThe FastVector Team",
  "landing_page_headline": "Vector Search Without Borders",
  "landing_page_subheadline": "FastVector is the only open-source vector database that runs entirely in WebAssembly — in the browser, at the edge, or in any JavaScript runtime. Zero infrastructure required.",
  "landing_page_cta": "Star on GitHub — it is free and open-source",
  "instagram_caption": "Vector search in the browser. No servers. No DevOps. Just WebAssembly. 🚀 FastVector is open-source and free — link in bio. #WebAssembly #VectorDatabase #EdgeAI #OpenSource #DevTools",
  "youtube_description": "In this video we walk through FastVector — an open-source vector database that runs entirely in WebAssembly. We cover the architecture, show a live demo of semantic search running in the browser, and benchmark it against traditional vector databases.\\n\\nFastVector GitHub: https://github.com/fastvector\\n\\nTimestamps:\\n0:00 Introduction\\n1:30 The infrastructure problem\\n3:00 What is WebAssembly\\n5:00 FastVector architecture\\n8:00 Live demo\\n12:00 Benchmarks\\n15:00 Getting started\\n\\n#WebAssembly #VectorDatabase #EdgeAI",
  "meta_title": "FastVector — Open-Source Vector Database for WebAssembly",
  "meta_description": "FastVector is a lightweight open-source vector database that runs entirely in WebAssembly. Add semantic search to any JavaScript app with zero infrastructure.",
  "call_to_action": "Star FastVector on GitHub and try vector search in your next project — no infrastructure required.",
  "confidence_score": 0.88
}
"""
