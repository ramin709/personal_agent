import './ConversationTitle.css'

type content = string

type ConversationTitleProps = {
    content: content
}
const ConversationTitle = ({content}: ConversationTitleProps) => {
    return (
        <div className="ConversationTitleContainer">
            <h2 className="ConversationTitle">
                {content}
            </h2>
        </div>
    )
}

export default ConversationTitle