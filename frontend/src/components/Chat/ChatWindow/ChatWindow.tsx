import ConversationTitle from '../../Conversations/ConversationTitle/ConversationTitle'
import ChatInput from '../ChatInput/ChatInput'
import ChatMessage from '../ChatMessage/ChatMessage'
import './ChatWindow.css'

const ChatWindow = () => {
    return (
        <div className='ChatSectionContainer'>
            <ConversationTitle content='Chat' />
            <div className='ChatWindowContainer'>
                <div className="ChatContainer">
                    <ChatMessage type='user' />
                    <ChatMessage type='agent' />
                    <ChatMessage type='user' />
                    <ChatMessage type='agent' />
                    <ChatMessage type='user' />
                    <ChatMessage type='agent' />
                    <ChatMessage type='user' />
                    <ChatMessage type='agent' />
                    <ChatMessage type='user' />
                    <ChatMessage type='agent' />
                    <ChatMessage type='user' />
                    <ChatMessage type='agent' />
                </div>
                <ChatInput />
            </div>
        </div>
    )
}

export default ChatWindow