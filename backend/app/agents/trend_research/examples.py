"""
Few-shot example injected into the trend research system prompt.
One complete (ProductIntelligence + AudienceStrategy) → TrendResearch pair
improves schema compliance and reduces hallucination.
"""

FEW_SHOT_EXAMPLE = """
EXAMPLE INPUT:
{
  "product_intelligence": {
    "product_name": "FastVector",
    "product_category": "Database / Vector Database",
    "short_description": "An open-source lightweight vector database that runs entirely in WebAssembly.",
    "target_problem": "Existing vector databases require heavy infrastructure and cannot run in constrained or browser-based environments.",
    "key_features": ["WebAssembly runtime", "Open-source", "Lightweight footprint", "Vector similarity search"],
    "use_cases": ["Client-side semantic search", "Edge AI applications", "Serverless vector retrieval"],
    "competitive_advantages": ["Runs in WebAssembly unlike Pinecone or Weaviate", "Open-source with no vendor lock-in"],
    "technical_stack": ["WebAssembly", "Rust"],
    "supported_platforms": ["Browser", "Node.js", "Deno", "Cloudflare Workers"],
    "pricing_model": "Open-source / Free"
  },
  "audience_strategy": {
    "primary_audience": "Frontend and full-stack developers building AI-powered web applications",
    "industry": "Software Development / AI Infrastructure",
    "pain_points": ["High infrastructure cost of traditional vector databases", "Inability to run vector search in the browser or at the edge"],
    "preferred_platforms": ["GitHub", "Dev.to", "Hacker News", "Twitter/X"],
    "preferred_content_formats": ["Technical blog posts", "Code tutorials", "Benchmark comparisons"],
    "technical_level": "High",
    "customer_journey_stage": "Awareness to Consideration"
  }
}

EXAMPLE OUTPUT:
{
  "trending_topics": ["WebAssembly for AI workloads", "Edge AI inference", "Serverless vector search", "In-browser machine learning"],
  "primary_keywords": ["vector database WebAssembly", "lightweight vector search", "open source vector database", "edge vector database"],
  "secondary_keywords": ["wasm vector store", "browser vector search", "serverless embeddings", "client-side semantic search"],
  "long_tail_keywords": ["how to run vector search in the browser", "vector database without server", "WebAssembly vector similarity search tutorial", "open source alternative to Pinecone"],
  "competitor_positioning": ["Pinecone requires managed cloud infrastructure", "Weaviate needs a dedicated server", "Chroma is Python-first with no browser support", "Qdrant has no WebAssembly runtime"],
  "market_opportunities": ["Growing demand for edge AI with no server dependency", "Developer frustration with vendor lock-in in vector database market", "Rising adoption of WebAssembly beyond the browser"],
  "search_intent": "Informational and navigational — developers researching lightweight vector database options and evaluating open-source alternatives",
  "content_gaps": ["No existing tutorials for vector search running entirely in the browser", "Lack of benchmark comparisons between WebAssembly and native vector databases", "Missing guides for integrating vector search into Cloudflare Workers"],
  "industry_trends": ["Shift toward edge computing for AI workloads", "Increasing adoption of Rust for systems programming", "WebAssembly expanding beyond browser use cases"],
  "recommended_hashtags": ["#WebAssembly", "#VectorDatabase", "#EdgeAI", "#OpenSource", "#Rust", "#SemanticSearch"],
  "platform_trends": ["GitHub trending repositories in AI tooling", "Hacker News interest in WebAssembly performance", "Dev.to tutorials on embedding and vector search gaining traction"],
  "seasonal_opportunities": ["AI developer conference season (Q2/Q3)", "Open-source contribution drives around Hacktoberfest"],
  "emerging_topics": ["On-device AI inference", "Privacy-preserving search without server-side data", "WebAssembly Component Model for modular AI tooling"],
  "recommended_angles": ["Performance benchmark: FastVector vs Pinecone at the edge", "Tutorial: Add semantic search to your React app with zero backend", "Why WebAssembly is the future of lightweight AI infrastructure"],
  "keyword_clusters": ["WebAssembly + AI", "Edge + Vector Search", "Open Source + Database", "Browser + Semantic Search", "Serverless + Embeddings"],
  "confidence_score": 0.83
}
"""
