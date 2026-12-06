from pydantic import BaseModel
from typing import Any


class PlanStepSnapshot(BaseModel):
    step: int
    plan_desc: str
    tool: str
    tool_arguments: dict[str, Any]
    reasoning_required: bool
    type: str
    depends_on: list[int]
    output: list[str]