import './ChatMessage.css'
import ReactMarkdown from 'react-markdown'
type ChatMessageProps = {
    type: 'user' | 'assistant',
    content: string
}

const ChatMessage = ({ type, content }: ChatMessageProps) => {
    return (
        <div className={type == 'user' ? "UserMessageContainer" : "AgentMessageContainer"}>
            <div className={type == 'user' ? "UserMessageContent" : "AgentMessageContent"}>
                <div className="MessageContainer">
                    <ReactMarkdown>
                        {content}
                    </ReactMarkdown>
                </div>
            </div>
        </div>
    )
}

export default ChatMessage