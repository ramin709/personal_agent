import { useState, useEffect, useCallback } from "react";
import type { Conversation } from "../types/chat";
import { conversationApi } from "../services/api/conversationApi";

export const useConversation = () => {
    
    const [conversations, setConversations] = useState<Conversation[]>([])
    const [selectedConversationId, setSelectedConversationId] = useState<string | null>(null)
    const [isCreating, setIsCreating] = useState<boolean>(false)
    const [isLoading, setIsLoading] = useState<boolean>(true)
    const [error, setError] = useState<string | null>(null)

    const load_conversations = useCallback(async() => {

        setIsLoading(true)
        setError(null)

        try {

            const data = await conversationApi.getAll()
            setConversations(data)
            
        } catch (error) {

            setError(
                error instanceof Error ? error.message : "Failed to get conversations"
            )
            
        } finally {
            setIsLoading(false)
        }

    }, [])

    const createConversation = useCallback(async(title: string) => {
        setIsCreating(true)
        setError(null)

        try {

            const result = await conversationApi.create(title)
            
            setConversations(current => [
                ...current, result
            ])

            setSelectedConversationId(result?.conversation_id)

            return result
            
        } catch (error) {
            setError(
                error instanceof Error ? error.message : "Failed to create conversation"
            )

            return null
        } finally{
            setIsCreating(false)
        }
    }, [])


    const get_conversation = useCallback((conversation_id: string) => {
        setSelectedConversationId(conversation_id)
    }, [])

    useEffect(() => {
        load_conversations()
    },[load_conversations])

    return {
        conversations,
        selectedConversationId,
        isCreating,
        isLoading,
        error,
        load_conversations,
        get_conversation,
        createConversation
    }


}