from AgentApp.graph.state import AgentState
from AgentApp.utils.json_parsing import safe_json_load
from AgentApp.initialize_llm import get_llm
from backend.app.models.execution import ExecutionEventType

def planning_node(state:AgentState, config):

    llm = get_llm()

    event_sink = config["configurable"].get("event_sink")

    if event_sink:
        event_sink(ExecutionEventType.PLANNING_STARTED, {})
        print("Planning Started")

    """ print(f"Found and inserted the following memories to the planner: {state['retrieved_memory']}") """

    if not state["critic_comment"]:
        prompt = f"""
    You are the planning component of an AI agent.

    Your task is to create a complete execution plan BEFORE any
    actions are taken.

    User's ultimate goal:
    {state["user_goal"]}

    TOOL SELECTION POLICY:

    Before creating the plan, determine whether the user's goal
    requires external actions or access to external information.

    Use an LLM-only plan when:
    - The user asks for general explanations, definitions, or conceptual knowledge.
    - The user asks for code examples that can be generated from general knowledge.
    - The user asks for reasoning, comparisons, or recommendations that do not
    require inspecting external resources.
    - The required information is already available in the conversation or
    relevant retrieved memory.

    Use tools only when:
    - The user explicitly asks to inspect, search, or modify files or repositories.
    - The task requires accessing information that is not available in the
    conversation, memory, or the model's general knowledge.
    - The user requests an actual external action.

    IMPORTANT:
    - The availability of a tool does not mean it should be used.
    - Do not inspect repositories or files merely because they exist.
    - Do not assume that a general technical question is related to the user's
    personal projects.
    - Do not introduce user-specific context unless it is relevant to
    the explicitly stated goal.
    - Prefer the simplest plan that fully achieves the user's goal.

    Retrieved memory:
    {state['retrieved_memory']}

    Only use the retrieved memory if they are related to the user goal
    (addressed directly in the user ultimate goal), else, ignore them completely.

    Available tools:
    - list_directory(path="...")
    - create_directory(path="...")
    - read_file(path="...")
    - write_file(path="...", content="...", overwrite=True/False)
    - search_repositories (query="...")
    - get_repository(owner= "ramin709", repo= "...")
    - list_repository_files(owner: "ramin709",repo= "...", path = "...",)
    - read_repository_file(owner: "ramin709", repo: "..." , path: "...",)

    STEP SCHEMA:

    Each step must represent one atomic executable action.

    A step may be:
    - A tool invocation.
    - An LLM reasoning or generation operation.

    For type="tool":
    - tool must contain the exact tool name.
    - tool_arguments must contain the required arguments.
    - All arguments must follow the corresponding tool schema.

    For type="llm":
    - tool must be "llm".
    - Do not include tool_arguments.
    - The execution framework is responsible for providing the
    relevant context and task instructions to the LLM.

    Create a minimal, ordered sequence of actions required to
    achieve the goal.

    Each step must be atomic and perform exactly one job.

    Steps do not necessarily require tool calls. Use LLM steps
    for reasoning, interpretation, analysis, or content generation
    when no external tool is needed.

    Plan steps must specify the exact tool calls and arguments
    when a tool is required.

    If an argument depends on information that will only be available
    after a future step is executed, DO NOT invent the value.
    Use placeholders instead.

    Always use "final_outcome" for the "output" variable of the last step, if plan only has one step, apply the same principle to the only step too.

    DEPENDENCY REFERENCES:

    Use $ references whenever a step needs data produced by a previous step.

    Syntax:

    $variable
    $variable.field
    $variable.field[0]
    $variable.field[0].nested_field

    The root variable MUST exactly match one of the output variables
    declared by a dependency step.

    Examples:

    "$search_results.repositories[0].owner"
    "$search_results.repositories[0].name"
    "$file_list[0]"
    "$repository_info.default_branch"

    Never use:
    "TBD"
    "unknown"
    "<repository_name>"
    "{{repository_name}}"

    Rules:
    1. Plan the entire task from start to finish.
    2. Each step must be an executable action or a clear computation.
    3. Do not execute any tools.
    4. Do not provide the final answer.
    5. Do not include unnecessary steps.
    6. Do not assume information that is necessary for a decision but has not yet
    been obtained.

    Do not add inspection or discovery steps unless the result is actually
    required to determine a later action.
    7. Set "reasoning_required" according to whether additional reasoning is needed
    AT EXECUTION TIME.

    Set it to False when:
    - the tool is already determined,
    - all required arguments are already known,
    - no interpretation or decision is needed,
    - and the action can be executed directly.

    Set it to True only when execution requires:
    - interpreting information returned by a previous tool,
    - choosing between multiple possible actions,
    - deciding tool arguments that are not yet known,
    - resolving ambiguity,
    - or making a decision based on newly obtained information.

    The planning process itself does NOT count as execution-time reasoning.

    The length or complexity of tool arguments does NOT make reasoning necessary.
    A write_file operation with a fully specified path and content must use False.

    Remember to always put the output of the last step in the 'output' variable with the name final_outcome,
    Example: "output": ["final_outcome"] for the last step of the plan (or the first step if the plan only has one step).


    Return a plan in only JSON with this format (The following is an example only):
    {{
        "plan" : [
            {{
                "step": 1,
                "plan_desc": "...",
                "tool": "...",
                "tool_arguments": {{"query": "value"}},
                "reasoning_required": false,
                "type": "tool",
                "depends_on": [],
                "output": ["search_results"]

            }},

            {{
                "step": 2,
                "plan_desc": "...",
                "tool": "",
                "tool_arguments": "",
                "reasoning_required": true,
                "type": "llm",
                "depends_on": [1],
                "output": []
            }},
            .
            .
            .
        ]
    }}
    """

    else:
        prompt = f""" 
            You are the planning component of an AI agent.

        Your task is to create a complete execution plan BEFORE any
        actions are taken considering the critic reasoning provided.

        Your previous plan was:
        {state['plan']}

        And the critic comment is:
        {state["critic_comment"]}

        User's ultimate goal:
        {state["user_goal"]}

        TOOL SELECTION POLICY:

        Before creating the plan, determine whether the user's goal
        requires external actions or access to external information.

        Use an LLM-only plan when:
        - The user asks for general explanations, definitions, or conceptual knowledge.
        - The user asks for code examples that can be generated from general knowledge.
        - The user asks for reasoning, comparisons, or recommendations that do not
        require inspecting external resources.
        - The required information is already available in the conversation or
        relevant retrieved memory.

        Use tools only when:
        - The user explicitly asks to inspect, search, or modify files or repositories.
        - The task requires accessing information that is not available in the
        conversation, memory, or the model's general knowledge.
        - The user requests an actual external action.

        IMPORTANT:
        - The availability of a tool does not mean it should be used.
        - Do not inspect repositories or files merely because they exist.
        - Do not assume that a general technical question is related to the user's
        personal projects.
        - Do not introduce user-specific context unless it is relevant to
        the explicitly stated goal.
        - Prefer the simplest plan that fully achieves the user's goal.


        Available tools:
        - list_directory(path="...")
        - create_directory(path="...")
        - read_file(path="...")
        - write_file(path="...", content="...", overwrite=True/False)
        - search_repositories (query="...")
        - get_repository(owner= "ramin709", repo= "...")
        - list_repository_files(owner: "ramin709",repo= "...", path = "...",)
        - read_repository_file(owner: "ramin709", repo: "..." , path: "...",)

        STEP SCHEMA:

        Each step must represent one atomic executable action.

        A step may be:
        - A tool invocation.
        - An LLM reasoning or generation operation.

        For type="tool":
        - tool must contain the exact tool name.
        - tool_arguments must contain the required arguments.
        - All arguments must follow the corresponding tool schema.

        For type="llm":
        - tool must be "llm".
        - Do not include tool_arguments.
        - The execution framework is responsible for providing the
        relevant context and task instructions to the LLM.

        Create a minimal, ordered sequence of actions required to
        achieve the goal.

        Each step must be atomic and perform exactly one job.

        Steps do not necessarily require tool calls. Use LLM steps
        for reasoning, interpretation, analysis, or content generation
        when no external tool is needed.

        Plan steps must specify the exact tool calls and arguments
        when a tool is required.

        If an argument depends on information that will only be available
        after a future step is executed, DO NOT invent the value.
        Use placeholders instead.

        Always use "final_outcome" for the "output" variable of the last step. 

        DEPENDENCY REFERENCES:

        Use $ references whenever a step needs data produced by a previous step.

        Syntax:

        $variable
        $variable.field
        $variable.field[0]
        $variable.field[0].nested_field

        The root variable MUST exactly match one of the output variables
        declared by a dependency step.

        Examples:

        "$search_results.repositories[0].owner"
        "$search_results.repositories[0].name"
        "$file_list[0]"
        "$repository_info.default_branch"

        Never use:
        "TBD"
        "unknown"
        "<repository_name>"
        "{{repository_name}}"

        Rules:
        1. Plan the entire task from start to finish.
        2. Each step must be an executable action or a clear computation.
        3. Do not execute any tools.
        4. Do not provide the final answer.
        5. Do not include unnecessary steps.
        6. Do not assume information that is necessary for a decision but has not yet
        been obtained.

        Do not add inspection or discovery steps unless the result is actually
        required to determine a later action.
        7. Set "reasoning_required" according to whether additional reasoning is needed
        AT EXECUTION TIME.

        Set it to False when:
        - the tool is already determined,
        - all required arguments are already known,
        - no interpretation or decision is needed,
        - and the action can be executed directly.

        Set it to True only when execution requires:
        - interpreting information returned by a previous tool,
        - choosing between multiple possible actions,
        - deciding tool arguments that are not yet known,
        - resolving ambiguity,
        - or making a decision based on newly obtained information.

        The planning process itself does NOT count as execution-time reasoning.

        The length or complexity of tool arguments does NOT make reasoning necessary.
        A write_file operation with a fully specified path and content must use False.

        Remember to always put the output of the last step in the 'output' variable with the name final_outcome,
        Example: "output": ["final_outcome"] for the last step of the plan.

        Return a plan in only JSON with this format (The following is an example only):
        {{
            "plan" : [
                {{
                    "step": 1,
                    "plan_desc": "...",
                    "tool": "...",
                    "tool_arguments": {{"query": "value"}},
                    "reasoning_required": false,
                    "type": "tool",
                    "depends_on": [],
                    "output": ["search_results"]

                }},

                {{
                    "step": 2,
                    "plan_desc": "...",
                    "tool": "",
                    "tool_arguments": "",
                    "reasoning_required": true,
                    "type": "llm",
                    "depends_on": [1],
                    "output": ["final_outcome"]
                }},
                .
                .
                .
            ]
        }}            

        """

        
    result = llm.invoke(prompt)

    """ print("\n=== Raw Planning ===")
    print(result) """
    try:
        plan_steps = safe_json_load(result.content)
    except Exception as e:
        print("\n[WARNING] Root JSON failed:")
        print(repr(result.content))
        print(e)
    normalized = []
    for plan in plan_steps["plan"]:
        if (
            isinstance(plan, dict)
        ):
            normalized.append({
                "step": int(plan["step"]),
                "plan_desc": str(plan["plan_desc"]),
                "tool": str(plan["tool"]),
                "tool_arguments": dict(plan["tool_arguments"]),
                "reasoning_required": bool(plan["reasoning_required"]),
                "type": str(plan["type"]),
                "depends_on": list(plan.get("depends_on", [])),
                "output": list(plan.get("output", []))
            })

    if event_sink:
        event_sink(ExecutionEventType.PLANNING_COMPLETED, {"plan": normalized, "plan_origin": "planner"})
        print("Planning Completed")
    return {
        "plan": normalized,
        "plan_origin": "planner"
    }

