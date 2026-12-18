import './ConversationItem.css'

type active = boolean

type ConversationItemProps = {
    active?: active,
    content: string,
    onClick?: Function
}

const ConversationItem = ({active, content, onClick}: ConversationItemProps) => {
    return(
        <div className={`ItemContainer ${active === true ? "active" : ""}`} onClick={()=> onClick()}
            role='button' tabIndex={0}
        >
            <div className="ItemContent">
                <span className='ItemText'>{content}</span>
            </div>
        </div>
    )
}

export default ConversationItem