import './ConversationTitle.css'

type ConversationTitleProps = {
    content: string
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