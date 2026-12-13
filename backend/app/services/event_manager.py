from datetime import datetime, timezone
from uuid import uuid4
import asyncio
import threading
from backend.app.models.execution import Execution, ExecutionStatus, ExecutionEvent, ExecutionEventType, ExecutionSnapshot


class EventManager:
    def __init__(self):
        self.executions = {}
        self.event_history = {}
        self.subscribers = {}
        self.event_sequence = {}
        self.snapshots = {}
        self.execution_loops = {}
        self.lock = threading.RLock()

    def create_execution(
        self,
        conversation_id,
        user_message_id,
        execution_id_given=None
    ):
        execution_id = execution_id_given or str(uuid4())

        execution = Execution(
            execution_id=execution_id,
            conversation_id=conversation_id,
            user_message_id=user_message_id,
            status=ExecutionStatus.QUEUED,
            started_at=None,
            finished_at=None,
        )

        with self.lock:
            if execution_id in self.executions:
                raise ValueError(f"Execution {execution_id} already exists")

            self.executions[execution_id] = execution
            self.event_history[execution_id] = []
            self.subscribers[execution_id] = set()
            self.event_sequence[execution_id] = 1
            self.snapshots[execution_id] = None

        return execution
    def update_snapshot(self, execution_id, state):

        with self.lock:
            execution = self.executions.get(execution_id)

            if execution is None:
                raise KeyError(f"Execution {execution_id} not found")

            snapshot_data = build_snapshot_data(state)

            snapshot = ExecutionSnapshot(
                execution_id=execution.execution_id,
                conversation_id=execution.conversation_id,
                status=execution.status,
                started_at=execution.started_at,
                finished_at=execution.finished_at,
                **snapshot_data
            )

            self.snapshots[execution_id] = snapshot

            self.publish(
                execution_id,
                ExecutionEventType.STATE_UPDATED,
                {"snapshot": snapshot.model_dump(mode="json")}
            )

            return snapshot
    
    def get_snapshot(self, execution_id):
        with self.lock:
            if execution_id not in self.executions:
                raise KeyError(f"Execution {execution_id} not found")

            snapshot = self.snapshots[execution_id]

            return snapshot.model_copy(deep=True) if snapshot else None
    
    def set_status(self, execution_id, new_status):

        with self.lock:
            execution = self.executions.get(execution_id)

            if execution is None:
                raise KeyError(f"Execution {execution_id} not found")

            allowed_transitions = {
                ExecutionStatus.QUEUED: [
                    ExecutionStatus.RUNNING,
                    ExecutionStatus.FAILED
                ],
                ExecutionStatus.RUNNING: [
                    ExecutionStatus.COMPLETED,
                    ExecutionStatus.FAILED
                ],
                ExecutionStatus.COMPLETED: [],
                ExecutionStatus.FAILED: [],
            }

            if new_status not in allowed_transitions[execution.status]:
                raise ValueError(
                    f"Invalid status transition: "
                    f"{execution.status.value} -> {new_status.value}"
                )

            execution.status = new_status

            now = datetime.now(timezone.utc)

            if new_status == ExecutionStatus.RUNNING:
                execution.started_at = now
            else:
                execution.finished_at = now

            event_mapping = {
                ExecutionStatus.RUNNING: ExecutionEventType.EXECUTION_STARTED,
                ExecutionStatus.COMPLETED: ExecutionEventType.EXECUTION_COMPLETED,
                ExecutionStatus.FAILED: ExecutionEventType.EXECUTION_FAILED,
            }

            snapshot = self.snapshots[execution_id]

            if snapshot is not None:
                self.snapshots[execution_id] = snapshot.model_copy(
                    update={
                        "status": new_status,
                        "started_at": execution.started_at,
                        "finished_at": execution.finished_at
                    }
                )

            self.publish(
                execution_id,
                event_mapping[new_status],
                {"status": new_status.value}
            )

            return execution
    def publish(self, execution_id, event_type, data):

        with self.lock:
            exec = self.executions[execution_id]

            event = ExecutionEvent(
                event_id=str(uuid4()),
                conversation_id=exec.conversation_id,
                execution_id=execution_id,
                type=event_type,
                timestamp=datetime.now(timezone.utc),
                data=data,
                sequence=self.event_sequence[execution_id]
            )

            self.event_history[execution_id].append(event)
            self.event_sequence[execution_id] += 1

            subscribers = list(self.subscribers[execution_id])
            loop = self.execution_loops.get(execution_id)

        if subscribers and loop is not None and not loop.is_closed():
            for subscriber in subscribers:
                try:
                    loop.call_soon_threadsafe(
                        subscriber.put_nowait,
                        event
                    )
                except RuntimeError:
                    # Event loop was closed during scheduling.
                    pass

        return event
    
    def get_exec(self, execution_id):
        with self.lock:
            execution = self.executions.get(execution_id)

            if execution is None:
                raise KeyError(f"Execution {execution_id} not found")

            return execution.model_copy(deep=True)

    def get_events(self, execution_id):
        with self.lock:
            if execution_id not in self.executions:
                raise KeyError(f"Execution {execution_id} not found")

            return [
                event.model_copy(deep=True)
                for event in self.event_history[execution_id]
            ]
    
    def get_events_since(self, execution_id, sequence):
        with self.lock:
            if execution_id not in self.executions:
                raise KeyError(f"Execution {execution_id} not found")

            return [
                event.model_copy(deep=True)
                for event in self.event_history[execution_id]
                if event.sequence > sequence
            ]
    
    async def subscribe(self, execution_id):
        with self.lock:
            if execution_id not in self.executions:
                raise KeyError(f"Execution {execution_id} not found")

            loop = asyncio.get_running_loop()

            existing_loop = self.execution_loops.get(execution_id)

            if existing_loop is not None and existing_loop is not loop:
                raise RuntimeError("Execution belongs to another event loop")

            self.execution_loops[execution_id] = loop

            queue = asyncio.Queue()
            self.subscribers[execution_id].add(queue)

            return queue

    def unsubscribe(self, execution_id, queue):
        with self.lock:
            if queue in self.subscribers[execution_id]:
                self.subscribers[execution_id].remove(queue)

            if not self.subscribers[execution_id]:
                self.execution_loops.pop(execution_id, None)

    async def subscribe_with_replay(
        self,
        execution_id: str,
        last_sequence: int = 0
    ):
        with self.lock:
            if execution_id not in self.executions:
                raise KeyError(f"Execution {execution_id} not found")

            loop = asyncio.get_running_loop()

            existing_loop = self.execution_loops.get(execution_id)

            if existing_loop is not None and existing_loop is not loop:
                raise RuntimeError("Execution belongs to another event loop")

            queue = asyncio.Queue()

            self.subscribers[execution_id].add(queue)
            self.execution_loops[execution_id] = loop

            missed_events = [
                event.model_copy(deep=True)
                for event in self.event_history[execution_id]
                if event.sequence > last_sequence
            ]

            execution = self.executions[execution_id].model_copy(deep=True)

            return queue, missed_events, execution
    

def build_snapshot_data(state: dict) -> dict:
    return {
        "user_goal": state.get("user_goal", ""),
        "plan": state.get("plan", []),
        "current_plan_step": state.get("current_plan_step", 0),
        "current_step": state.get("current_step", 0),
        "completed_steps": state.get("completed_steps", []),
        "plan_origin": state.get("plan_origin", ""),
        "plan_modified": state.get("plan_modified", False),
        "critic_comment": state.get("critic_comment", {}),
        "variables": state.get("variables", {}),
        "retrieved_memory": state.get("retrieved_memory", []),
        "planning_history": state.get("planning_history", []),
        "replanning_history": state.get("replanning_history", []),
    }
    

event_manager = EventManager()

""" execution = manager.create_execution("conv-1", "msg-1")

print(execution.status)

manager.set_status(
    execution.execution_id,
    ExecutionStatus.RUNNING
)

print(execution.status)

manager.set_status(
    execution.execution_id,
    ExecutionStatus.COMPLETED
)

print(manager.get_snapshot(execution.execution_id))

print(execution.status)
print(execution.started_at)
print(execution.finished_at)
print(manager.get_events(execution.execution_id))
 """