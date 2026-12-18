from AgentApp.graph.agent_graph import build_graph
from backend.app.models.execution import Execution
from backend.app.services.event_manager import event_manager
import os

def prepare_execution(conversation_id: str, user_message_id: str, execution_id_given=None) -> Execution:
    execution = event_manager.create_execution(
        conversation_id,
        user_message_id,
        execution_id_given= execution_id_given
    )
    return execution


def main(prompt: str, execution_id: str):

    print("GRAPH PID:", os.getpid())
    print("GRAPH TOKEN:", bool(os.getenv("GITHUB_TOKEN")))

    agent = build_graph()

    initial_state = {
        "messages": [("user", prompt)],
        "user_goal": prompt,
        "reasoning": "",
        "plan": [],
        "critic_comment": {},
        "current_plan_step": 0,
        "current_step": 0,
        "completed_steps": [],
        "variables": {},
        "plan_origin": "",
        "plan_modified": False,
        "retrieved_memory": [],
        "planning_history": [],
        "replanning_history": []
    }

    def event_sink(event_type, data):
        event_manager.publish(execution_id, event_type, data)


    last_state = None

    for state in agent.stream(
            initial_state,
            config={"configurable": {"event_sink": event_sink}},
            stream_mode="values"
    ):
        event_manager.update_snapshot(execution_id, state)
        last_state = state

    if last_state is None:
        raise RuntimeError("Agent produced no output")

    result = last_state["variables"]["final_outcome"]

    return result