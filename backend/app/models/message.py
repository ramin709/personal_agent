from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Literal, Optional

class Message(BaseModel):
    message_id: str
    conversation_id: str

    role: Literal["user", "assistant"]
    content: str

    execution_id: Optional[str] = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

class SendMessageRequest(BaseModel):
    content: str = Field(min_length=1)

class ExecutionAcceptedResponse(BaseModel):
    conversation_id: str
    user_message_id: str
    execution_id: str
    status: str