"""
Few-shot example injected into the visual brief system prompt.
One complete (all six upstream objects) → VisualBriefResult pair
improves schema compliance and reduces hallucination.
"""

FEW_SHOT_EXAMPLE = """
EXAMPLE INPUT:
{
  "product_intelligence": {
    "product_name": "FastVector",
    "short_description": "An open-source lightweight vector database that runs entirely in WebAssembly.",
    "key_features": ["WebAssembly runtime", "Open-source", "Lightweight footprint"],
    "competitive_advantages": ["Runs in WebAssembly"]
  },
  "audience_strategy": {
    "primary_audience": "Frontend and full-stack developers building AI-powered web applications",
    "recommended_tone": "Technical, direct, and developer-friendly",
    "value_proposition": "The only vector database that runs entirely in WebAssembly"
  },
  "trend_research": {
    "primary_keywords": ["vector database WebAssembly", "lightweight vector search"],
    "recommended_hashtags": ["#WebAssembly", "#VectorDatabase", "#EdgeAI"]
  },
  "content_plan": {
    "campaign_theme": "Vector Search Without Borders",
    "storytelling_angle": "Remove the last infrastructure barrier to in-browser AI",
    "hook_strategy": "Open with the problem — developers frustrated by heavy vector database infrastructure"
  },
  "generated_content": {
    "blog_title": "Vector Search Without Borders: Run AI-Powered Search Anywhere with FastVector",
    "blog_intro": "Every developer building an AI-powered app hits the same wall: vector databases are powerful, but they demand servers.",
    "landing_page_headline": "Vector Search Without Borders"
  },
  "seo_optimized_content": {
    "optimized_blog": "# Vector Search Without Borders: Run AI-Powered Search Anywhere with FastVector",
    "optimized_meta_title": "FastVector — Open-Source Vector Database WebAssembly | Lightweight Vector Search"
  }
}

EXAMPLE OUTPUT:
{
  "hero_image_prompt": "Modern tech illustration showing a globe with interconnected nodes and WebAssembly logo, representing distributed vector search. Clean, minimalist design with blue and purple gradients. Developer-friendly aesthetic. High resolution, 16:9 aspect ratio.",
  "linkedin_banner_prompt": "Professional tech banner: FastVector logo on left, WebAssembly symbol integrated into design, text 'Vector Search Without Borders' in bold sans-serif. Blue and purple color scheme. 1200x627px.",
  "twitter_image_prompt": "Minimalist tech graphic: 'Vector Search Without Borders' headline, FastVector logo, WebAssembly icon. Dark background with neon blue accents. 1024x512px. Developer-focused design.",
  "instagram_post_prompt": "Vibrant tech illustration: stylized vector database concept with WebAssembly elements. Bright blue, purple, and cyan colors. Modern, clean design. 1080x1080px. Includes FastVector branding.",
  "instagram_carousel_prompt": "5-slide carousel: 1) Hero with 'Vector Search Without Borders', 2) Problem visualization, 3) WebAssembly advantage, 4) Code snippet aesthetic, 5) CTA with GitHub logo. Consistent color palette throughout.",
  "blog_feature_image_prompt": "Technical illustration: WebAssembly runtime environment with vector database concept. Rust and JavaScript symbols. Clean, professional design. 1200x600px. Suitable for technical blog post.",
  "newsletter_header_prompt": "Email header graphic: 'Vector Search Without Borders' with FastVector logo. Subtle gradient background. Professional tech aesthetic. 600x200px.",
  "thumbnail_prompt": "YouTube thumbnail: Bold 'FastVector' text, WebAssembly logo, shocked developer expression (optional). High contrast colors: blue, purple, white. 1280x720px.",
  "infographic_prompt": "Vertical infographic comparing traditional vector databases vs FastVector. Icons for infrastructure, performance, ease-of-use. WebAssembly highlighted. Blue and purple color scheme.",
  "illustration_style": "Modern, minimalist tech illustration with clean lines and geometric shapes. Developer-friendly aesthetic. Avoid photorealism.",
  "photography_style": "Not applicable — use illustrations and graphics only. No photography.",
  "color_palette": ["#0066FF", "#6600FF", "#00D9FF", "#FFFFFF", "#1A1A2E"],
  "typography": "Sans-serif fonts only. Primary: Inter or Roboto Bold for headlines. Secondary: Inter or Roboto Regular for body text. Minimum 16px for readability.",
  "layout_recommendations": [
    "Hero image: place logo top-left, headline center, WebAssembly icon bottom-right",
    "Social posts: headline top, logo bottom, 20% padding on all sides",
    "Blog feature: headline overlay on image, 40% opacity dark background for text readability",
    "Infographic: vertical layout, 3-4 sections, consistent spacing between elements"
  ],
  "icon_style": "Flat design with subtle shadows. Consistent stroke width (2px). Use WebAssembly, database, and code symbols.",
  "branding_guidelines": "Always include FastVector logo. Use WebAssembly official logo where appropriate. Maintain consistent color palette across all visuals. Ensure developer-friendly aesthetic in all designs.",
  "visual_cta": "GitHub star icon with 'Star on GitHub' text in white on blue background. Alternatively: 'Try the Demo' with arrow icon.",
  "negative_prompt": "Avoid: photorealism, corporate stock photos, generic tech imagery, cluttered designs, serif fonts, bright neon colors, 3D renders, animated elements, watermarks",
  "image_dimensions": {
    "hero_image": "1920x1080",
    "linkedin_banner": "1200x627",
    "twitter_image": "1024x512",
    "instagram_post": "1080x1080",
    "blog_feature": "1200x600",
    "newsletter_header": "600x200",
    "thumbnail": "1280x720"
  },
  "confidence_score": 0.87
}
"""
