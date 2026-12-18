
import { useState } from 'react';

import type { Message } from '../../../types/chat';

import ConversationTitle from '../../Conversations/ConversationTitle/ConversationTitle';
import ChatInput from '../ChatInput/ChatInput';
import ChatMessage from '../ChatMessage/ChatMessage';

import './ChatWindow.css';

type ChatWindowProps = {
    messages: Message[];
    isLoading: boolean;
    isSending: boolean;
    onSendMessage: (content: string) => void;
};

const ChatWindow = ({
    messages,
    isLoading,
    isSending,
    onSendMessage
}: ChatWindowProps) => {

    const [input, setInput] = useState('');

    const handleSubmit = () => {
        const content = input?.trim();

        if (!content || isSending) return;

        onSendMessage(content);
        setInput('');
    };

    return (
        <div className="ChatSectionContainer">

            <ConversationTitle content="Chat" />

            <div className="ChatWindowContainer">

                <div className="ChatContainer">

                    {isLoading && <p>Loading messages...</p>}

                    {!isLoading && messages?.length === 0 && (
                        <p>Start a new conversation...</p>
                    )}

                    {!isLoading && messages?.map(message => (
                        <ChatMessage
                            key={message?.message_id}
                            type={message?.role}
                            content={message?.content}
                        />
                    ))}

                </div>

                <ChatInput
                    value={input}
                    onChange={setInput}
                    onSubmit={handleSubmit}
                    disabled={isSending}
                />

            </div>
        </div>
    );
};

export default ChatWindow;
