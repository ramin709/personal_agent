from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Any
from backend.app.models.agent_graph import PlanStepSnapshot

class ExecutionStatus(Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ExecutionEventType(Enum):
    EXECUTION_STARTED = "execution.started"
    EXECUTION_FAILED = "execution.failed"
    EXECUTION_COMPLETED = "execution.completed"
    EXECUTION_CANCELLED = "execution.cancelled"
    
    STEP_STARTED = "step.started"
    STEP_FAILED = "step.failed"
    STEP_COMPLETED = "step.completed"

    PLANNING_STARTED = "planning.started"
    PLANNING_COMPLETED = "planning.completed"
    
    CRITIC_STARTED = "critic.started"
    CRITIC_COMPLETED = "critic.completed"
    
    REPLANNING_STARTED = "replanning.started"
    REPLANNING_COMPLETED = "replanning.completed"
    
    MEMORY_RETRIEVAL_STARTED = "memory.retrieval.started"
    MEMORY_RETRIEVAL_COMPLETED = "memory.retrieval.completed"
    
    MEMORY_STORAGE_STARTED = "memory.storage.started"
    MEMORY_STORAGE_COMPLETED = "memory.storage.completed"

    STATE_UPDATED = "state.updated"

class ExecutionEvent(BaseModel):
    event_id: str
    conversation_id: str
    execution_id: str
    type: ExecutionEventType
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    data: dict[str, Any] = Field(default_factory=dict)
    sequence: int = Field(ge=1)

class Execution(BaseModel):
    execution_id: str
    conversation_id: str
    user_message_id: str
    status: ExecutionStatus = ExecutionStatus.QUEUED
    started_at: datetime | None = None
    finished_at: datetime | None = None

class ExecutionSnapshot(BaseModel):
    execution_id: str
    conversation_id: str
    status: ExecutionStatus

    user_goal: str
    plan: list[PlanStepSnapshot]
    current_plan_step: int
    current_step: int
    completed_steps: list[str]

    plan_origin: str
    plan_modified: bool
    critic_comment: dict
    variables: dict
    retrieved_memory: list[dict]
    planning_history: list[dict]
    replanning_history: list[dict]

    started_at: datetime | None = None
    finished_at: datetime | None = None

