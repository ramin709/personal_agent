
export interface Conversation {
    conversation_id: string;
    title: string;
    active_execution_id: string | null;
    created_at: string;
    updated_at: string;
}

export interface Message {
    message_id: string;
    conversation_id: string;
    role: 'user' | 'assistant';
    content: string;
    execution_id: string | null;
    created_at: string;
}

export interface SendMessageRequest {
    content: string;
}

export interface ExecutionAcceptedResponse {
    conversation_id: string;
    user_message_id: string;
    execution_id: string;
    status: string;
}
