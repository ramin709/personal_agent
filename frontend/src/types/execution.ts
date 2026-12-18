import type { RetrievedMemory } from "./memory";

export type ExecutionStatus =
    | 'queued'
    | 'running'
    | 'completed'
    | 'failed'
    | 'cancelled';

export type ExecutionEventType =
    | 'execution.started'
    | 'execution.failed'
    | 'execution.completed'
    | 'execution.cancelled'
    | 'step.started'
    | 'step.failed'
    | 'step.completed'
    | 'planning.started'
    | 'planning.completed'
    | 'critic.started'
    | 'critic.completed'
    | 'replanning.started'
    | 'replanning.completed'
    | 'memory.retrieval.started'
    | 'memory.retrieval.completed'
    | 'memory.storage.started'
    | 'memory.storage.completed'
    | 'state.updated';

export interface ExecutionEvent<T = Record<string, unknown>> {
    event_id: string;
    conversation_id: string;
    execution_id: string;
    type: ExecutionEventType;
    timestamp: string;
    data: T;
    sequence: number;
}

export interface PlanStepSnapshot {
    step: number;
    plan_desc: string;
    tool: string;
    tool_arguments: Record<string, unknown>;
    reasoning_required: boolean;
    type: string;
    depends_on: number[];
    output: string[];
}

export interface ExecutionSnapshot {
    execution_id: string;
    conversation_id: string;
    status: ExecutionStatus;
    user_goal: string;
    plan: PlanStepSnapshot[];
    current_plan_step: number;
    current_step: number;
    completed_steps: string[];
    plan_origin: string;
    plan_modified: boolean;
    critic_comment: Record<string, unknown>;
    variables: Record<string, unknown>;
    retrieved_memory: RetrievedMemory[];
    planning_history: Record<string, unknown>[];
    replanning_history: Record<string, unknown>[];
    started_at: string | null;
    finished_at: string | null;
}

export interface ReceivedExecutionEvent {
    type: ExecutionEventType;
    sequence: number;
    data: Record<string, unknown>;
}