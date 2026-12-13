from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Optional

class Conversation(BaseModel):
    conversation_id: str
    title: str = "New Conversation"

    active_execution_id: Optional[str] = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )