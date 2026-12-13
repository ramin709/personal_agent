from backend.app.models.conversation import Conversation
from backend.app.models.message import Message
from backend.app.database import Database, database
from typing import Optional, Literal
from pymongo import DESCENDING, ASCENDING
from uuid import uuid4
import asyncio

class ConversationService:

    def __init__(self, db: Database):
        self.db = db

    
    async def list_conversations(self) -> list[Conversation]:
        cursor = self.db.conversations.find().sort(
            "updated_at", DESCENDING
        )

        documents = await cursor.to_list(length=100)

        return [
            Conversation.model_validate(document)
            for document in documents
        ]

    async def create_conversation(self, title: str = "New Conversation") -> Conversation:
        conversation = Conversation(conversation_id=str(uuid4()), title=title)

        await self.db.conversations.insert_one(conversation.model_dump())

        return conversation
    
    async def get_conversation(
        self,
        conversation_id: str
    ) -> Optional[Conversation]:

        document = await self.db.conversations.find_one(
            {"conversation_id": conversation_id}
        )

        if document is None:
            return None

        return Conversation.model_validate(document)


    async def get_messages(
        self,
        conversation_id: str
    ) -> list[Message]:

        cursor = self.db.messages.find(
            {"conversation_id": conversation_id}
        ).sort("created_at", ASCENDING)

        documents = await cursor.to_list(length=1000)

        return [
            Message.model_validate(document)
            for document in documents
        ]
    
    async def add_message(
        self,
        conversation_id: str,
        message_content: str,
        role: Literal["user", "assistant"],
        execution_id: Optional[str] = None
    ) -> Message:

        conversation = await self.get_conversation(conversation_id)

        if conversation is None:
            raise ValueError("Conversation not found")

        message = Message(
            message_id=str(uuid4()),
            conversation_id=conversation_id,
            role=role,
            content=message_content,
            execution_id=execution_id
        )

        await self.db.messages.insert_one(message.model_dump())

        await self.db.conversations.update_one(
            {"conversation_id": conversation_id},
            {"$set": {"updated_at": message.created_at}}
        )

        return message
    

conversation_service = ConversationService(database)


""" database = Database()
conv_service = ConversationService(database)
async def main():
    try:
        await database.connect()

        print("Database:", database.db.name)
        print("Connection successful!")

        conv = await conv_service.create_conversation("Test conversation")
        list_convs = await conv_service.list_conversations()
        print(list_convs)

        get = await conv_service.get_conversation(conv.conversation_id)
        print(get.title)

        

    finally:
        await database.close()

if __name__ == "__main__":
    asyncio.run(main()) """