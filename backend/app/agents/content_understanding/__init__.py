from app.agents.content_understanding.agent import ContentUnderstandingAgent, CONTEXT_KEY
from app.agents.registry import registry

# Register once at import time. Importing this package is sufficient.
registry.register(ContentUnderstandingAgent)

__all__ = ["ContentUnderstandingAgent", "CONTEXT_KEY"]
