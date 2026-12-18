import { useEffect, useCallback, useRef, useState } from 'react';
import { useExecution } from '../../hooks/useExecution';
import AgentInspector from '../../components/Agent/AgentInspector/AgentInspector';
import ChatList from '../../components/Chat/ChatList/ChatList';
import ChatWindow from '../../components/Chat/ChatWindow/ChatWindow';
import { useConversation } from '../../hooks/useConversation';
import { useChat } from '../../hooks/useChat';
import './ChatPage.css';

const ChatPage = () => {
    const {
        conversations,
        createConversation,
        error,
        isCreating,
        isLoading,
        get_conversation,
        selectedConversationId
    } = useConversation();

    const {
        messages,
        isLoading: isLoadingMessages,
        isSending,
        error: chatError,
        getMessages,
        sendMessage
    } = useChat();

    const activeExecutionConversationId = useRef<string | null>(null);


    const handleSendMessage = async (content: string) => {
        if (!selectedConversationId) return;
    
        const conversationId = selectedConversationId;
    
        const response = await sendMessage(
            conversationId,
            content
        );
    
        if (!response) return;
    
        activeExecutionConversationId.current = conversationId;
        setExecutionConversationId(conversationId);
    
        await startExecution(response.execution_id);
    };

    const [executionConversationId, setExecutionConversationId] = useState<string | null>(null);

    const handleExecutionFinished = useCallback(() => {
        const conversationId = activeExecutionConversationId.current;

        if (conversationId) {
            getMessages(conversationId);
        }

        activeExecutionConversationId.current = null;
        setExecutionConversationId(null);
    }, [getMessages]);

    const {
        status: executionStatus,
        startExecution,
        snapshot,
        storedMemories
    } = useExecution({
        onFinished: handleExecutionFinished
    });

    // Load messages whenever selected conversation changes
    useEffect(() => {
        if (selectedConversationId) {
            getMessages(selectedConversationId);
        }
    }, [selectedConversationId, getMessages]);

    return (
        <>
            <div className="ChatPageContainer">
                <ChatList
                    conversations={conversations}
                    error={error}
                    isCreating={isCreating}
                    isLoading={isLoading}
                    onCreateConversation={createConversation}
                    onSelectConversation={get_conversation}
                    selectedConversationId={selectedConversationId}
                />

                <ChatWindow
                    messages={messages}
                    isLoading={isLoadingMessages}
                    isSending={
                        isSending ||
                        (
                            executionConversationId === selectedConversationId &&
                            (executionStatus === 'queued' || executionStatus === 'running')
                        )
                    }
                    onSendMessage={handleSendMessage}
                />
            </div>

            <div className="ChatPageAgentContainer">
                <AgentInspector snapshot={snapshot} storedMemories={storedMemories} />
            </div>
        </>
    );
};

export default ChatPage;