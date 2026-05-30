import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader2 } from 'lucide-react';

interface Message {
  sender: 'user' | 'agent';
  text: string;
}

export default function ChatInterface() {
  const [messages, setMessages] = useState<Message[]>([
    { sender: 'agent', text: "Systems loaded. Ask me to scan your calendar and prioritize your tasks." }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userPrompt = input;
    setInput('');
    setMessages(prev => [...prev, { sender: 'user', text: userPrompt }]);
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/agent/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userPrompt }),
      });
      
      const data = await response.json();
      setMessages(prev => [...prev, { sender: 'agent', text: data.response || "No context parsed." }]);
    } catch (err) {
      setMessages(prev => [...prev, { sender: 'agent', text: "Network pipeline exception occurred connecting to service." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col flex-1 max-w-4xl w-full mx-auto my-6 bg-zinc-900/40 border border-zinc-800/80 rounded-xl overflow-hidden backdrop-blur-md">
      {/* Scrollable Output Arena */}
      <div className="flex-1 p-6 overflow-y-auto space-y-4 min-h-[450px]">
        {messages.map((msg, idx) => (
          <div key={idx} className={`flex gap-3 max-w-3xl ${msg.sender === 'user' ? 'ml-auto flex-row-reverse' : ''}`}>
            <div className={`h-8 w-8 rounded-md flex items-center justify-center shrink-0 border ${
              msg.sender === 'user' ? 'bg-fuchsia-950/40 border-fuchsia-500/40 text-fuchsia-400' : 'bg-cyan-950/40 border-cyan-500/40 text-cyan-400'
            }`}>
              {msg.sender === 'user' ? <User size={16} /> : <Bot size={16} />}
            </div>
            <div className={`p-4 rounded-xl leading-relaxed text-sm ${
              msg.sender === 'user' 
                ? 'bg-zinc-900 border border-zinc-800 text-zinc-200' 
                : 'bg-zinc-950/60 border border-cyan-500/10 text-zinc-100 shadow-[inset_0_1px_20px_rgba(6,182,212,0.02)]'
            }`}>
              <span className="whitespace-pre-wrap">{msg.text}</span>
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex gap-3 max-w-xl">
            <div className="h-8 w-8 rounded-md bg-cyan-950/40 border border-cyan-500/40 text-cyan-400 flex items-center justify-center">
              <Loader2 size={16} className="animate-spin" />
            </div>
            <div className="p-4 bg-zinc-950/40 border border-cyan-500/5 text-zinc-400 italic text-sm rounded-xl flex items-center gap-2">
              Agent orchestrating integrations and processing tools...
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input Tray */}
      <form onSubmit={handleSendMessage} className="p-4 bg-zinc-950/60 border-t border-zinc-800/60 flex gap-3">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask your assistant to cross-reference pipelines..."
          className="flex-1 bg-zinc-900 border border-zinc-800 focus:border-cyan-500/60 text-zinc-100 placeholder-zinc-500 text-sm px-4 rounded-lg outline-none transition-colors duration-200"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="p-3 bg-cyan-600 hover:bg-cyan-500 disabled:bg-zinc-800 disabled:text-zinc-600 text-zinc-950 font-bold rounded-lg transition-all duration-200 shrink-0 shadow-[0_0_15px_rgba(6,182,212,0.2)] disabled:shadow-none"
        >
          <Send size={16} />
        </button>
      </form>
    </div>
  );
}