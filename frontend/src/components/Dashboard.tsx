import React from 'react';
import { Calendar, CheckSquare, ShieldCheck } from 'lucide-react';

export default function Dashboard() {
  const handleGoogleConnect = () => {
    window.location.href = 'http://localhost:8000/auth/google';
  };

  return (
    <div className="p-6 bg-zinc-950 border-b border-cyan-500/20 shadow-[0_4px_20px_rgba(6,182,212,0.05)]">
      <div className="max-w-5xl mx-auto flex flex-col md:flex-row items-center justify-between gap-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-fuchsia-500">
            Personal First Mate Hub
          </h1>
          <p className="text-sm text-zinc-400 mt-1">Manage active workspace sync pipelines and permissions.</p>
        </div>
        
        <div className="flex flex-wrap gap-4">
          <button 
            onClick={handleGoogleConnect}
            className="flex items-center gap-2 px-4 py-2.5 bg-zinc-900 border border-cyan-500/40 hover:border-cyan-400 text-cyan-400 font-medium text-xs rounded-md uppercase tracking-wider transition-all duration-300 shadow-[0_0_10px_rgba(6,182,212,0.1)] hover:shadow-[0_0_15px_rgba(6,182,212,0.3)]"
          >
            <Calendar size={16} />
            Connect Google Calendar
          </button>

          <div className="flex items-center gap-2 px-4 py-2.5 bg-zinc-900 border border-fuchsia-500/20 text-fuchsia-400 text-xs rounded-md uppercase tracking-wider">
            <CheckSquare size={16} />
            Notion Configured
            <ShieldCheck size={14} className="text-emerald-400 ml-1" />
          </div>
        </div>
      </div>
    </div>
  );
}