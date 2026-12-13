
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from backend.app.services.conversation_service import conversation_service
from backend.app.models.message import SendMessageRequest, ExecutionAcceptedResponse
from backend.app.services.execution_service import execution_service

router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"]
)

conv_service = conversation_service


class CreateConversationRequest(BaseModel):
    title: str = "New Conversation"


@router.get("")
async def list_all_conversations():

    return await conv_service.list_conversations()


@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str):

    result = await conv_service.get_conversation(conversation_id)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    return result


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_conversation(request: CreateConversationRequest):

    return await conv_service.create_conversation(request.title)


@router.get("/{conversation_id}/messages")
async def get_messages(conversation_id: str):

    conversation = await conv_service.get_conversation(conversation_id)

    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    return await conv_service.get_messages(conversation_id)


@router.post(
    "/{conversation_id}/messages",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=ExecutionAcceptedResponse
)
async def send_message(
    conversation_id: str,
    request: SendMessageRequest
):
    return await execution_service.process_message(
        conversation_id=conversation_id,
        content=request.content
    )
    

    


    
