import { useState } from 'react';
import Message from './Message';

export default function ChatInterface({ apiUrl }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = { sender: 'user', text: input };
    setMessages(prev => [...prev, userMessage]);
    const question = input; // Save before clearing
    setInput('');
    setLoading(true);

    try {
      console.log('Sending question:', question); // Debug log
      
      const res = await fetch(`${apiUrl}/ask`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: question })
      });
      
      console.log('Response status:', res.status); // Debug log
      
      if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.detail || 'Request failed');
      }
      
      const data = await res.json();
      console.log('Response data:', data); // Debug log
      
      const botMessage = {
        sender: 'bot',
        text: data.answer,
        sources: data.sources
      };
      
      setMessages(prev => [...prev, botMessage]);
    } catch (err) {
      console.error('Error:', err); // Debug log
      setMessages(prev => [...prev, {
        sender: 'bot',
        text: 'Error: ' + err.message,
        sources: []
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-[600px]">
      {/* Chat messages */}
      <div className="flex-1 overflow-y-auto bg-gray-800 rounded-t-lg p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 mt-20">
            <p className="text-xl">Ask me anything about Minecraft!</p>
            <p className="text-sm mt-2">Try: "How do I craft a diamond pickaxe?"</p>
          </div>
        )}
        
        {messages.map((msg, i) => (
          <Message key={i} message={msg} />
        ))}
        
        {loading && (
          <div className="text-gray-400 animate-pulse">Thinking...</div>
        )}
      </div>

      {/* Input form */}
      <form onSubmit={handleSubmit} className="bg-gray-700 p-4 rounded-b-lg flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about Minecraft..."
          className="flex-1 bg-gray-600 text-white px-4 py-2 rounded focus:outline-none focus:ring-2 focus:ring-green-500"
          disabled={loading}
        />
        <button
          type="submit"
          disabled={loading}
          className="bg-green-600 hover:bg-green-700 px-6 py-2 rounded font-semibold disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </div>
  );
}