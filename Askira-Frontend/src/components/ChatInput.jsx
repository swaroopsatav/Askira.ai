import { useState } from 'react';
import CommandButtons from './CommandButtons';

export default function ChatInput({ onSend }) {
  const [message, setMessage] = useState('');

  const handleSend = () => {
    if (message.trim()) {
      onSend(message);
      setMessage('');
    }
  };

  return (
    <div>
      <CommandButtons onCommand={cmd => { setMessage(cmd); onSend(cmd); }} />
      <div className="flex gap-2">
        <input
          className="flex-1 border rounded px-3 py-2"
          value={message}
          onChange={e => setMessage(e.target.value)}
          placeholder="Type your message or use a command..."
          onKeyDown={e => e.key === 'Enter' && handleSend()}
        />
        <button
          className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 transition"
          onClick={handleSend}
        >
          Send
        </button>
      </div>
      <p className="text-xs text-gray-500 mt-1">
        Tip: Try <code>/focus</code>, <code>/time</code>, <code>/study</code>, <code>/motivate</code>, or <code>/mindfulness</code>!
      </p>
    </div>
  );
} 