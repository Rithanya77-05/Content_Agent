from app.agents.seo_optimizer.agent import SEOOptimizationAgent, CONTEXT_OUTPUT_KEY
from app.agents.registry import registry

registry.register(SEOOptimizationAgent)

__all__ = ["SEOOptimizationAgent", "CONTEXT_OUTPUT_KEY"]
