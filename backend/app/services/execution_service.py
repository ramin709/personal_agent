from fastapi import HTTPException, status
from backend.app.database import Database
import asyncio
from backend.app.models.execution import ExecutionStatus
from backend.app.services.conversation_service import ConversationService
import run_agent
import logging
from backend.app.services.conversation_service import conversation_service
from backend.app.database import database
from backend.app.services.event_manager import event_manager

logger = logging.getLogger(__name__)

class ExecutionService:

    def __init__(
        self,
        manager,
        db: Database,
        conv_service: ConversationService
    ) -> None:
        self.manager = manager
        self.db = db
        self.conv_service = conv_service
        self.background_tasks = set()

    async def _run_execution(
        self,
        conversation_id: str,
        content: str,
        execution_id: str
    ):
        try:
            self.manager.set_status(
                execution_id,
                ExecutionStatus.RUNNING
            )

            agent_response = await asyncio.to_thread(
                run_agent.main,
                prompt=content,
                execution_id=execution_id
            )

            await self.conv_service.add_message(
                conversation_id=conversation_id,
                message_content=agent_response,
                role="assistant",
                execution_id=execution_id
            )

            self.manager.set_status(
                execution_id,
                ExecutionStatus.COMPLETED
            )

        except Exception:
            logger.exception(
                "Execution %s failed",
                execution_id
            )

            try:
                execution = self.manager.get_exec(execution_id)

                if execution.status in (
                    ExecutionStatus.QUEUED,
                    ExecutionStatus.RUNNING
                ):
                    self.manager.set_status(
                        execution_id,
                        ExecutionStatus.FAILED
                    )

            except Exception:
                logger.exception(
                    "Failed to update execution status: %s",
                    execution_id
                )

        finally:
            try:
                await self.db.conversations.update_one(
                    {
                        "conversation_id": conversation_id,
                        "active_execution_id": execution_id
                    },
                    {
                        "$set": {
                            "active_execution_id": None
                        }
                    }
                )
            except Exception:
                logger.exception(
                    "Failed to release conversation lock: %s",
                    conversation_id
                )

    async def process_message(self, conversation_id: str, content: str):

        conversation = await self.conv_service.get_conversation(
            conversation_id
        )

        if conversation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )

        result = await self.db.conversations.update_one(
            {
                "conversation_id": conversation_id,
                "active_execution_id": None
            },
            {
                "$set": {
                    "active_execution_id": "pending"
                }
            }
        )

        if result.matched_count == 0:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Conversation is already processing a message"
            )

        execution = None

        try:
            user_message = await self.conv_service.add_message(
                conversation_id=conversation_id,
                message_content=content,
                role="user"
            )

            execution = run_agent.prepare_execution(
                conversation_id=conversation_id,
                user_message_id=user_message.message_id
            )

            changed = await self.db.conversations.update_one(
                {
                    "conversation_id": conversation_id,
                    "active_execution_id": "pending"
                },
                {
                    "$set": {
                        "active_execution_id": execution.execution_id
                    }
                }
            )

            if changed.modified_count == 0:
                raise RuntimeError("Failed to assign execution to conversation")

        except Exception:
            if execution is not None:
                try:
                    self.manager.set_status(
                        execution.execution_id,
                        ExecutionStatus.FAILED
                    )
                except Exception:
                    logger.exception(
                        "Failed to mark execution as FAILED: %s",
                        execution.execution_id
                    )

            try:
                await self.db.conversations.update_one(
                    {
                        "conversation_id": conversation_id,
                        "active_execution_id": "pending"
                    },
                    {"$set": {"active_execution_id": None}}
                )
            except Exception:
                logger.exception(
                    "Failed to release pending conversation lock: %s",
                    conversation_id
                )

            raise

        task = asyncio.create_task(
            self._run_execution(
                conversation_id=conversation_id,
                content=content,
                execution_id=execution.execution_id
            )
        )

        self.background_tasks.add(task)
        task.add_done_callback(self.background_tasks.discard)

        return {
            "conversation_id": conversation_id,
            "user_message_id": user_message.message_id,
            "execution_id": execution.execution_id,
            "status": execution.status.value
        }
    

execution_service = ExecutionService(manager=event_manager, db= database, conv_service=conversation_service)