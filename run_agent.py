from AgentApp.graph.agent_graph import build_graph
from backend.app.models.execution import ExecutionStatus
from backend.app.services.event_manager import EventManager

def main():
    agent = build_graph()

    user_question = (
        "Examine my NLP ReceipeQA project on my github account and explain its architecture to me"
    )

    initial_state = {

        "messages": [
            (
                "user",
                user_question
            )
        ],

        "user_goal": user_question,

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

    manager = EventManager()


    exec = manager.create_execution("conversation-1", "message-1")
    
    def event_sink(event_type, data):
        manager.publish(exec.execution_id, event_type, data)

    manager.set_status(exec.execution_id, ExecutionStatus.RUNNING)

    try:
        for state in agent.stream(initial_state, config = {"configurable": {"event_sink": event_sink}} ,stream_mode="values"):            
            manager.update_snapshot(exec.execution_id, state)
            last_state = state
            print("Next step")
        
        manager.set_status(exec.execution_id, ExecutionStatus.COMPLETED)
        print(last_state["variables"]["final_outcome"])

    except Exception as e:
        manager.set_status(exec.execution_id, ExecutionStatus.FAILED)
        raise e


if __name__ == "__main__":
    main()