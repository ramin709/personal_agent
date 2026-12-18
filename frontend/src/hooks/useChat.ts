
import { useState, useCallback, useRef, useEffect } from 'react';

import type {
    Message,
    ExecutionAcceptedResponse
} from '../types/chat';

import { conversationApi } from '../services/api/conversationApi';

export const useChat = () => {
    const [messages, setMessages] = useState<Message[]>([]);
    const [isSending, setIsSending] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const requestId = useRef(0)

    // Fetch messages
    const getMessages = useCallback(async (conversationId: string) => {
        const currentRequest = ++requestId.current;
    
        setIsLoading(true);
        setError(null);
    
        try {
            const data = await conversationApi.getMessages(conversationId);
    
            if (currentRequest !== requestId.current) return;
    
            setMessages(data);
    
        } catch (err) {
            if (currentRequest !== requestId.current) return;
    
            setError(
                err instanceof Error
                    ? err.message
                    : 'Cannot get messages'
            );
    
        } finally {
            if (currentRequest === requestId.current) {
                setIsLoading(false);
            }
        }
    }, []);

    // Send message
    const sendMessage = useCallback(async (
        conversationId: string,
        content: string
    ): Promise<ExecutionAcceptedResponse | null> => {
        if (!content.trim()) return null;

        setIsSending(true);
        setError(null);

        try {
            const response = await conversationApi.sendMessage(
                conversationId,
                content
            );

            // Refresh messages to retrieve the persisted user message
            const updatedMessages = await conversationApi.getMessages(
                conversationId
            );

            setMessages(updatedMessages);

            // Pass execution information to the caller
            return response;

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : 'Cannot send message'
            );

            return null;
        } finally {
            setIsSending(false);
        }
    }, []);

    return {
        messages,
        setMessages,
        isLoading,
        isSending,
        error,
        getMessages,
        sendMessage
    };
};
