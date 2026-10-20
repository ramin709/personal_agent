import './ChatMessage.css'

type ChatType = 'user' | 'agent'

type ChatMessageProps = {
    type: ChatType
}

const ChatMessage = ({ type }: ChatMessageProps) => {
    return (
        <div className={type == 'user' ? "UserMessageContainer" : "AgentMessageContainer"}>
            <div className={type == 'user' ? "UserMessageContent" : "AgentMessageContent"}>
                <div className="MessageContainer">
                    This is a test message
                </div>
            </div>
        </div>
    )
}

export default ChatMessage