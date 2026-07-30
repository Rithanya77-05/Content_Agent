from app.agents.trend_research.agent import TrendResearchAgent, CONTEXT_OUTPUT_KEY
from app.agents.registry import registry

registry.register(TrendResearchAgent)

__all__ = ["TrendResearchAgent", "CONTEXT_OUTPUT_KEY"]
