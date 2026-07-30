"""
Few-shot example injected into the content planner system prompt.
One complete (ProductIntelligence + AudienceStrategy + TrendResearch) → ContentPlan
pair improves schema compliance and reduces hallucination.
"""

FEW_SHOT_EXAMPLE = """
EXAMPLE INPUT:
{
  "product_intelligence": {
    "product_name": "FastVector",
    "product_category": "Database / Vector Database",
    "short_description": "An open-source lightweight vector database that runs entirely in WebAssembly.",
    "target_problem": "Existing vector databases require heavy infrastructure.",
    "key_features": ["WebAssembly runtime", "Open-source", "Lightweight footprint"],
    "use_cases": ["Client-side semantic search", "Edge AI applications"],
    "pricing_model": "Open-source / Free"
  },
  "audience_strategy": {
    "primary_audience": "Frontend and full-stack developers building AI-powered web applications",
    "preferred_platforms": ["GitHub", "Dev.to", "Hacker News", "Twitter/X"],
    "preferred_content_formats": ["Technical blog posts", "Code tutorials", "Benchmark comparisons"],
    "recommended_tone": "Technical, direct, and developer-friendly",
    "messaging_angle": "Run vector search anywhere with zero infrastructure",
    "value_proposition": "The only vector database that runs entirely in WebAssembly",
    "call_to_action_style": "Try it now / Star on GitHub",
    "customer_journey_stage": "Awareness to Consideration"
  },
  "trend_research": {
    "trending_topics": ["WebAssembly for AI workloads", "Edge AI inference"],
    "primary_keywords": ["vector database WebAssembly", "lightweight vector search"],
    "long_tail_keywords": ["how to run vector search in the browser"],
    "content_gaps": ["No existing tutorials for vector search running in the browser"],
    "recommended_angles": ["Tutorial: Add semantic search to your React app with zero backend"],
    "recommended_hashtags": ["#WebAssembly", "#VectorDatabase", "#EdgeAI"],
    "platform_trends": ["GitHub trending repositories in AI tooling"]
  }
}

EXAMPLE OUTPUT:
{
  "campaign_objective": "Drive developer awareness and adoption of FastVector by demonstrating its unique WebAssembly runtime advantage",
  "campaign_theme": "Vector Search Without Borders — run AI-powered search anywhere, with zero infrastructure",
  "storytelling_angle": "Position FastVector as the tool that removes the last infrastructure barrier to in-browser AI",
  "content_pillars": ["WebAssembly education", "Vector search fundamentals", "Edge AI use cases", "Open-source community building", "Benchmark and performance proof"],
  "recommended_platforms": ["GitHub", "Dev.to", "Hacker News", "Twitter/X", "YouTube"],
  "publishing_sequence": ["Launch announcement blog post", "Getting started tutorial", "Benchmark comparison article", "Community showcase post", "Newsletter feature"],
  "posting_schedule": "3 pieces per week: 1 long-form technical post, 1 short tutorial, 1 community engagement post",
  "hook_strategy": "Open with the problem — developers frustrated by heavy vector database infrastructure — then reveal the WebAssembly solution",
  "cta_strategy": "Primary CTA: Star on GitHub. Secondary CTA: Try the live demo. Tertiary CTA: Join the Discord community.",
  "blog_outline": ["Introduction: The infrastructure problem with vector databases", "What is WebAssembly and why it matters for databases", "FastVector architecture overview", "Step-by-step integration tutorial", "Performance benchmarks vs Pinecone and Weaviate", "Conclusion and next steps"],
  "social_content_plan": ["Twitter thread: 5 reasons WebAssembly changes vector search forever", "Dev.to post: Build a semantic search bar in React with FastVector", "Hacker News Show HN: FastVector — vector search in the browser"],
  "newsletter_outline": ["Subject: Vector search just got lighter", "Opening hook: infrastructure frustration", "Product spotlight: FastVector capabilities", "Tutorial teaser with link", "Community stats and GitHub star count", "CTA: Try it this weekend"],
  "landing_page_structure": ["Hero: Zero-infrastructure vector search", "Problem statement section", "Solution overview with WebAssembly diagram", "Feature highlights", "Code snippet demo", "Benchmark comparison table", "Open-source CTA"],
  "keyword_allocation": ["Blog: vector database WebAssembly, lightweight vector search", "Landing page: open source vector database, edge vector database", "Social: #WebAssembly #VectorDatabase #EdgeAI"],
  "hashtag_allocation": ["Primary: #WebAssembly #VectorDatabase", "Secondary: #EdgeAI #OpenSource #Rust", "Community: #BuildInPublic #DevTools"],
  "platform_priorities": ["1. GitHub (community and stars)", "2. Dev.to (long-form technical content)", "3. Twitter/X (developer engagement)", "4. Hacker News (launch and Show HN)"],
  "success_metrics": ["GitHub stars growth rate", "Tutorial page unique visitors", "Demo page conversion rate", "Newsletter open rate", "Community Discord members"],
  "estimated_content_count": 12,
  "confidence_score": 0.87
}
"""
