from datetime import datetime, timezone
from uuid import uuid4
import asyncio

from backend.app.models.execution import Execution, ExecutionStatus, ExecutionEvent, ExecutionEventType, ExecutionSnapshot


class EventManager:
    def __init__(self):
        self.executions = {}
        self.event_history = {}
        self.subscribers = {}
        self.event_sequence = {}
        self.snapshots = {}

    def create_execution(self, conversation_id, user_message_id):
        execution_id = str(uuid4())

        execution = Execution(
            execution_id=execution_id,
            conversation_id=conversation_id,
            user_message_id=user_message_id,
            status=ExecutionStatus.QUEUED,
            started_at=None,
            finished_at=None,
        )

        self.executions[execution_id] = execution
        self.event_history[execution_id] = []
        self.subscribers[execution_id] = set()
        self.event_sequence[execution_id] = 1
        self.snapshots[execution_id] = None

        return execution
    
    def update_snapshot(self, execution_id, state):
        execution = self.executions[execution_id]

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
        if execution_id not in self.executions:
            raise KeyError(f"Execution {execution_id} not found")

        return self.snapshots[execution_id]
    
    def set_status(self, execution_id, new_status):
        execution = self.executions.get(execution_id)

        if execution is None:
            raise KeyError(f"Execution {execution_id} not found")

        allowed_transitions = {
            ExecutionStatus.QUEUED: [ExecutionStatus.RUNNING],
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

        elif new_status in (
            ExecutionStatus.COMPLETED,
            ExecutionStatus.FAILED
        ):
            execution.finished_at = now

        event_mapping = {
            ExecutionStatus.RUNNING: ExecutionEventType.EXECUTION_STARTED,
            ExecutionStatus.COMPLETED: ExecutionEventType.EXECUTION_COMPLETED,
            ExecutionStatus.FAILED: ExecutionEventType.EXECUTION_FAILED,
        }

        if self.snapshots[execution_id] is not None:
            self.snapshots[execution_id] = self.snapshots[
                execution_id
            ].model_copy(update={
                "status": new_status,
                "started_at": execution.started_at,
                "finished_at": execution.finished_at
            })

        self.publish(
            execution_id,
            event_mapping[new_status],
            {"status": new_status.value}
        )

        return execution
    
    def publish(self, execution_id, event_type, data):

        exec = self.executions[execution_id]
        event_id = str(uuid4())

        event = ExecutionEvent(
            event_id = event_id,
            conversation_id = exec.conversation_id,
            execution_id = execution_id,
            type = event_type,
            timestamp = datetime.now(timezone.utc),
            data = data,
            sequence = self.event_sequence[execution_id]
        )

        previous_history = self.event_history[execution_id]
        self.event_history[execution_id].append(event)
        self.event_sequence[execution_id] = self.event_sequence[execution_id] + 1

        for subscriber in self.subscribers[execution_id]:
            subscriber.put_nowait(event)

        return event
    
    def get_exec(self, execution_id):
        return self.executions[execution_id]

    def get_events(self, execution_id):
        exec = self.executions[execution_id]

        return self.event_history[execution_id]
    
    def subscribe(self, execution_id):
        if execution_id not in self.executions:
            raise KeyError(f"Execution {execution_id} not found")

        queue = asyncio.Queue()
        self.subscribers[execution_id].add(queue)

        return queue

    def unsubscribe(self, execution_id, queue):
        
        if queue in self.subscribers[execution_id]:
            self.subscribers[execution_id].remove(queue)
        
    """ get_snapshot(execution_id) """
    def get_events_since(self, execution_id, sequence):
        related_events = self.event_history[execution_id]

        needed_events = [e for e in related_events if e.sequence > sequence]

        return needed_events
    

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
    

""" manager = EventManager()

execution = manager.create_execution("conv-1", "msg-1")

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
print(manager.get_events(execution.execution_id)) """
