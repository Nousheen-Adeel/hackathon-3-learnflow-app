"""Pydantic models for code-review-agent."""

from pydantic import BaseModel
from typing import Optional


class TaskRequest(BaseModel):
    session_id: str
    input: str
    context: Optional[dict] = None


class TaskResponse(BaseModel):
    session_id: str
    output: str
    agent: str
    metadata: Optional[dict] = None


class HealthResponse(BaseModel):
    status: str
    service: str
