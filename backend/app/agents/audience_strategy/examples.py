"""
Few-shot example injected into the audience strategy system prompt.
One complete ProductIntelligence → AudienceStrategy pair improves schema
compliance and reduces hallucination.
"""

FEW_SHOT_EXAMPLE = """
EXAMPLE INPUT (ProductIntelligence):
{
  "product_name": "FastVector",
  "product_category": "Database / Vector Database",
  "short_description": "An open-source lightweight vector database that runs entirely in WebAssembly.",
  "target_problem": "Existing vector databases require heavy infrastructure and cannot run in constrained or browser-based environments.",
  "key_features": ["WebAssembly runtime", "Open-source", "Lightweight footprint", "Vector similarity search"],
  "benefits": ["No server required for edge deployments", "Easy to embed in any JavaScript environment", "Zero native dependencies"],
  "use_cases": ["Client-side semantic search", "Edge AI applications", "Serverless vector retrieval"],
  "competitive_advantages": ["Runs in WebAssembly unlike Pinecone or Weaviate", "Open-source with no vendor lock-in"],
  "technical_stack": ["WebAssembly", "Rust"],
  "supported_platforms": ["Browser", "Node.js", "Deno", "Cloudflare Workers"],
  "pricing_model": "Open-source / Free"
}

EXAMPLE OUTPUT:
{
  "primary_audience": "Frontend and full-stack developers building AI-powered web applications",
  "secondary_audiences": ["Edge computing engineers", "Serverless architects", "Open-source contributors"],
  "buyer_personas": ["JavaScript developer embedding semantic search in a SPA", "DevOps engineer reducing infrastructure costs with edge AI"],
  "industry": "Software Development / AI Infrastructure",
  "business_size": "Startup to mid-size technology companies",
  "decision_makers": ["Engineering Lead", "CTO", "Senior Software Engineer"],
  "pain_points": ["High infrastructure cost of traditional vector databases", "Inability to run vector search in the browser or at the edge", "Vendor lock-in with proprietary vector database providers"],
  "motivations": ["Reduce operational overhead", "Ship AI features without backend dependencies", "Leverage open-source tooling"],
  "objections": ["Maturity and production-readiness of a WebAssembly database", "Performance compared to native vector databases", "Community support and long-term maintenance"],
  "business_goals": ["Accelerate AI feature delivery", "Lower infrastructure spend", "Maintain full control over data"],
  "preferred_platforms": ["GitHub", "Dev.to", "Hacker News", "Twitter/X", "Discord developer communities"],
  "preferred_content_formats": ["Technical blog posts", "Code tutorials", "GitHub README", "Demo videos", "Benchmark comparisons"],
  "recommended_tone": "Technical, direct, and developer-friendly — no marketing fluff",
  "messaging_angle": "Run vector search anywhere — browser, edge, serverless — with zero infrastructure",
  "value_proposition": "The only vector database that runs entirely in WebAssembly, eliminating server dependencies for AI-powered applications",
  "call_to_action_style": "Try it now / Star on GitHub / Read the docs",
  "technical_level": "High — assumes familiarity with JavaScript, WebAssembly, and vector embeddings",
  "customer_journey_stage": "Awareness to Consideration — developers discovering the product and evaluating fit",
  "confidence_score": 0.85
}
"""
