from AgentApp.graph.state import AgentState
from memory.LongTerm import LongTermMemory
from backend.app.models.execution import ExecutionEventType

def memory_node(state: AgentState, config):

    if config:
        event_sink = config["configurable"].get("event_sink")
        event_sink(ExecutionEventType.MEMORY_RETRIEVAL_STARTED, {})
        print("Memory Retrieval Started")

    query = state["user_goal"]

    memory = LongTermMemory()

    experiences = memory.retrieve(query, memoryKey="experience", retrievalTopK=5, finalTopK=3)
    profile = memory.retrieve(query, memoryKey="user_profile", retrievalTopK=5, finalTopK=2)

    if event_sink:
        event_sink(ExecutionEventType.MEMORY_RETRIEVAL_COMPLETED, {"retrieved_memory": experiences + profile})
        print("Memory Retrieval Completed")

    return {
        "retrieved_memory": experiences + profile
    }