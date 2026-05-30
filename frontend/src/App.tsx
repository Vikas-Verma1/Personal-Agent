import React from 'react';
import Dashboard from './components/Dashboard';
import ChatInterface from './components/ChatInterface';

export default function App() {
  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 font-sans flex flex-col selection:bg-cyan-500/30 selection:text-cyan-200">
      <Dashboard />
      <main className="flex-1 flex flex-col px-4">
        <ChatInterface />
      </main>
    </div>
  );
}