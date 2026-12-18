import './ChatInput.css'

type ChatInputProps = {
    value: string;
    onChange: (value: string) => void;
    onSubmit: () => void;
    disabled?: boolean;
};

const ChatInput = ({ onChange, onSubmit, value, disabled }: ChatInputProps) => {
    return (
        <form className='ChatInputContainer' onSubmit={(e) => { e.preventDefault(); onSubmit() }}>
            <div className="InputContainer">
                <input type="text" className="ChatInput" value={value}
                    onChange={(event) => onChange(event.target.value)}
                    disabled={disabled}
                    placeholder="Message your agent..." />
            </div>
            <div className="ButtonContainer">
                <button className='ChatButton' disabled={disabled}>
                    <svg xmlns="http://www.w3.org/2000/svg" height={50} width={50} viewBox="0 0 640 640"><path fill="#fff" d="M342.6 73.4C330.1 60.9 309.8 60.9 297.3 73.4L137.3 233.4C124.8 245.9 124.8 266.2 137.3 278.7C149.8 291.2 170.1 291.2 182.6 278.7L288 173.3L288 544C288 561.7 302.3 576 320 576C337.7 576 352 561.7 352 544L352 173.3L457.4 278.7C469.9 291.2 490.2 291.2 502.7 278.7C515.2 266.2 515.2 245.9 502.7 233.4L342.7 73.4z" /></svg>
                </button>
            </div>
        </form>
    )
}

export default ChatInput