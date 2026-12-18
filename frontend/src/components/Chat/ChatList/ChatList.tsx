import type { Conversation } from '../../../types/chat'
import ConversationInput from '../../Conversations/ConversationInput/ConversationInput'
import ConversationItem from '../../Conversations/ConversationItem/ConversationItem'
import ConversationTitle from '../../Conversations/ConversationTitle/ConversationTitle'
import './ChatList.css'

type ChatListProps = {
    conversations: Conversation[];
    selectedConversationId: string | null;
    isLoading: boolean;
    isCreating: boolean;
    error: string | null;
    onSelectConversation: (id: string) => void;
    onCreateConversation: (title: string) => Promise<Conversation>;
}

const ChatList = ({ conversations, error, isCreating, isLoading, onCreateConversation, onSelectConversation, selectedConversationId }: ChatListProps) => {

    return (
        <div className="ChatListContainer">
            <ConversationTitle content='Conversations' />
            {isCreating ? "Creating..." : <ConversationInput onChange={onCreateConversation} />}
            {isLoading && <p>Loading conversations...</p>}
            {error && <p>{error}</p>}

            {conversations.sort((a: Conversation, b: Conversation) => new Date(b.created_at).getTime() -
                new Date(a.created_at).getTime()).map(conversation => (
                    <ConversationItem
                        key={conversation.conversation_id}
                        content={conversation.title}
                        active={
                            selectedConversationId === conversation.conversation_id
                        }
                        onClick={() =>
                            onSelectConversation(conversation.conversation_id)
                        }
                    />
                ))}
        </div>
    )
}

export default ChatList