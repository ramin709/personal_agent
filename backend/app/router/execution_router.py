
import asyncio
import json
import logging

from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import StreamingResponse

from backend.app.services.execution_service import execution_service
from backend.app.models.execution import ExecutionStatus, ExecutionEventType


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/executions",
    tags=["Executions"]
)

manager = execution_service.manager


def serialize_sse(event) -> str:
    data = json.dumps(
        event.data,
        ensure_ascii=False,
        default=str
    )

    return (
        f"id: {event.sequence}\n"
        f"event: {event.type.value}\n"
        f"data: {data}\n\n"
    )


@router.get("/{execution_id}/events")
async def stream_execution_events(
    execution_id: str,
    request: Request,
    last_sequence: int = 0
):
    last_event_id = request.headers.get("Last-Event-ID")

    if last_event_id is not None:
        try:
            last_sequence = int(last_event_id)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid Last-Event-ID header"
            )

    if last_sequence < 0:
        raise HTTPException(
            status_code=400,
            detail="last_sequence cannot be negative"
        )

    try:
        queue, missed_events, execution = (
            await manager.subscribe_with_replay(
                execution_id=execution_id,
                last_sequence=last_sequence
            )
        )

    except KeyError:
        raise HTTPException(
            status_code=404,
            detail="Execution not found"
        )

    async def event_stream():
        last_sent_sequence = last_sequence

        try:
            # Send events that were published before subscription.
            for event in missed_events:

                if await request.is_disconnected():
                    return

                if event.sequence <= last_sent_sequence:
                    continue

                yield serialize_sse(event)
                last_sent_sequence = event.sequence

            # If execution was already finished at subscription time,
            # replay is enough. No need to wait for more events.
            if execution.status in (
                ExecutionStatus.COMPLETED,
                ExecutionStatus.FAILED
            ):
                return

            # Listen for new events.
            while True:

                if await request.is_disconnected():
                    return

                try:
                    event = await asyncio.wait_for(
                        queue.get(),
                        timeout=15
                    )

                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
                    continue

                if event.sequence <= last_sent_sequence:
                    continue

                yield serialize_sse(event)
                last_sent_sequence = event.sequence

                current_execution = manager.get_exec(execution_id)

                if event.type in (
                    ExecutionEventType.EXECUTION_COMPLETED,
                    ExecutionEventType.EXECUTION_FAILED
                ):
                    return

        except asyncio.CancelledError:
            logger.info(
                "SSE connection cancelled for execution %s",
                execution_id
            )
            raise

        finally:
            manager.unsubscribe(execution_id, queue)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )

@router.get("/{execution_id}/snapshot")
async def get_execution_snapshot(execution_id: str):

    try:
        snapshot = manager.get_snapshot(execution_id)

    except KeyError:
        raise HTTPException(
            status_code=404,
            detail="Execution not found"
        )

    if snapshot is None:
        raise HTTPException(
            status_code=404,
            detail="Snapshot not available yet"
        )

    return snapshot
