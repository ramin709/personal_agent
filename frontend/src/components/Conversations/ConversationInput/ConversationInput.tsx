import { useState } from 'react'
import './ConversationInput.css'

type ConversationInputProps = {
    onChange: Function,
}

const ConversationInput = ({onChange}: ConversationInputProps) => {
    const [activeInput, setActiveInput] = useState<boolean>(false)

  return (
    <div className='ItemContainer'>
        {activeInput && <input type='text' className='ConversationInput' onKeyDown={(event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      onChange(event.currentTarget.value)
      setActiveInput(false)
    }
  }}></input>}
        {!activeInput && <p className='ConverationInputPlaceHolder' onClick={() => setActiveInput(true)}>Add new conversation</p>}
    </div>
  )
}

export default ConversationInput