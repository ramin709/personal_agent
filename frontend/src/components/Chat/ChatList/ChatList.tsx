import ConversationItem from '../../Conversations/ConversationItem/ConversationItem'
import ConversationTitle from '../../Conversations/ConversationTitle/ConversationTitle'
import './ChatList.css'

const ChatList = () => {
    return (
        <div className="ChatListContainer">
            <ConversationTitle content='Conversations' />
            <ConversationItem active={true} content='Reading Github Repository in Github for Ramin' />
            <ConversationItem content='File System Creation' />
            <ConversationItem content='Building ML project' />
        </div>
    )
}

export default ChatList