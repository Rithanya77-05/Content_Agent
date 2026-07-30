from fastapi import APIRouter
from app.api.routes import system, agents, pipeline

# Trigger agent registration by importing the agent packages.
import app.agents.content_understanding  # noqa: F401
import app.agents.audience_strategy       # noqa: F401
import app.agents.trend_research          # noqa: F401
import app.agents.content_planner         # noqa: F401
import app.agents.content_creator         # noqa: F401
import app.agents.seo_optimizer           # noqa: F401
import app.agents.visual_brief            # noqa: F401

router = APIRouter()
router.include_router(system.router, tags=["System"])
router.include_router(agents.router, prefix="/api/v1/agents", tags=["Agents"])
router.include_router(pipeline.router, prefix="/api/v1/pipeline", tags=["Pipeline"])
