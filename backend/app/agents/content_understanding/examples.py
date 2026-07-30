"""
Few-shot examples injected into the system prompt.
Showing the LLM one complete input→output pair dramatically improves
schema compliance and reduces hallucination.
"""

FEW_SHOT_EXAMPLE = """
EXAMPLE INPUT:
"We just launched FastVector — an open-source lightweight vector database running entirely in WebAssembly."

EXAMPLE OUTPUT:
{
  "product_name": "FastVector",
  "product_category": "Database / Vector Database",
  "short_description": "An open-source lightweight vector database that runs entirely in WebAssembly.",
  "long_description": "FastVector is an open-source vector database engineered for minimal footprint. By compiling to WebAssembly it can run in browsers, edge runtimes, and serverless environments without a native binary dependency.",
  "target_problem": "Existing vector databases require heavy infrastructure and cannot run in constrained or browser-based environments.",
  "key_features": ["WebAssembly runtime", "Open-source", "Lightweight footprint", "Vector similarity search"],
  "benefits": ["No server required for edge deployments", "Easy to embed in any JavaScript environment", "Zero native dependencies"],
  "use_cases": ["Client-side semantic search", "Edge AI applications", "Serverless vector retrieval"],
  "competitive_advantages": ["Runs in WebAssembly unlike Pinecone or Weaviate", "Open-source with no vendor lock-in"],
  "technical_stack": ["WebAssembly", "Rust"],
  "supported_platforms": ["Browser", "Node.js", "Deno", "Cloudflare Workers"],
  "pricing_model": "Open-source / Free",
  "confidence_score": 0.82
}
"""
