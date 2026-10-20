import AgentInspector from '../../components/Agent/AgentInspector/AgentInspector'
import ChatList from '../../components/Chat/ChatList/ChatList'
import ChatTitle from '../../components/Chat/ChatTitle/ChatTitle'
import ChatWindow from '../../components/Chat/ChatWindow/ChatWindow'
import './ChatPage.css'

const ChatPage = () => {
    return(
        <>
            <div className='ChatPageContainer'>
                <ChatList>

                </ChatList>
                
                <ChatWindow />
            </div>

            <div className="ChatPageAgentContainer">
                <AgentInspector />
            </div>
        </>
    )
}

export default ChatPage