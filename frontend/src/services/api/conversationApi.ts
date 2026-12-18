import { apiRequest } from "./apiClient";
import type { Conversation, ExecutionAcceptedResponse, SendMessageRequest, Message } from '../../types/chat.ts';

export const conversationApi = {

    getAll: () => apiRequest<Conversation[]>("/conversations"),

    getById: (id: string) => apiRequest<Conversation>(`/conversations/${id}`),

    getMessages: (conversation_id: string) => apiRequest<Message[]>(`/conversations/${conversation_id}/messages`),

    create: (title: string) => apiRequest<Conversation>("/conversations", {
        method: "POST",
        body: JSON.stringify({title})
    }),

    sendMessage: (conversation_id: string ,content: string) => apiRequest<ExecutionAcceptedResponse>(`/conversations/${conversation_id}/messages`,
        {
            method: "POST",
            body: JSON.stringify({content})
        }
    )
}