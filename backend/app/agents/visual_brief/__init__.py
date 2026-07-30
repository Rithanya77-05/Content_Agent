from app.agents.visual_brief.agent import VisualBriefAgent, CONTEXT_OUTPUT_KEY
from app.agents.registry import registry

registry.register(VisualBriefAgent)

__all__ = ["VisualBriefAgent", "CONTEXT_OUTPUT_KEY"]
