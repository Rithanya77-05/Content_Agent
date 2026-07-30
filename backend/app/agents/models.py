from __future__ import annotations

import uuid
from typing import Any
from pydantic import BaseModel, Field


class AgentRequest(BaseModel):
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    agent_name: str
    user_input: str
    context: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)


class AgentResponse(BaseModel):
    request_id: str
    agent_name: str
    success: bool
    execution_time: float  # seconds
    data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
