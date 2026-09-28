import React, { useEffect, useState } from 'react';
import { ShieldAlert, Activity, CheckCircle2, Bot } from 'lucide-react';

interface InvestigationProgressProps {
  progress: number;
  status: string;
}

export function InvestigationProgress({ progress, status }: InvestigationProgressProps) {
  const [messages, setMessages] = useState<string[]>([
    "Initializing Bob AI Core...",
    "Ingesting structured CSV evidence..."
  ]);

  useEffect(() => {
    if (progress > 30 && messages.length === 2) {
      setMessages(prev => [...prev, "Normalizing telecommunications data..."]);
    }
    if (progress > 60 && messages.length === 3) {
      setMessages(prev => [...prev, "Running cross-entity relationship detection..."]);
    }
    if (progress > 80 && messages.length === 4) {
      setMessages(prev => [...prev, "Identifying known fraud topologies...", "Finalizing case brief..."]);
    }
  }, [progress, messages.length]);

  return (
    <div className="min-h-screen bg-[#0e0e0e] text-white flex flex-col items-center justify-center py-10 px-4">
      <div className="w-full max-w-2xl bg-[#161616] border border-gray-800 rounded-xl p-10 shadow-2xl flex flex-col items-center text-center">
        
        <div className="relative mb-8">
           <div className="w-24 h-24 rounded-full border-4 border-gray-800 flex items-center justify-center">
             <Bot className="w-10 h-10 text-ibm-blue animate-pulse" />
           </div>
           <div 
             className="absolute inset-0 rounded-full border-4 border-bob-orange border-t-transparent animate-spin" 
           />
        </div>

        <h2 className="text-2xl font-light tracking-tight mb-2">
           Bob AI Agent is <span className="font-semibold text-bob-orange">{status}</span>
        </h2>
        <p className="text-gray-400 text-sm mb-8">
           Please wait while the investigation graph is constructed. This may take a few seconds.
        </p>

        {/* Progress Bar */}
        <div className="w-full bg-[#1e1e1e] rounded-full h-3 mb-2 border border-gray-700 overflow-hidden">
          <div 
            className="bg-ibm-blue h-full rounded-full transition-all duration-500 ease-out relative"
            style={{ width: `${progress}%` }}
          >
             <div className="absolute inset-0 bg-white/20 w-full animate-[shimmer_2s_infinite]" />
          </div>
        </div>
        <div className="w-full flex justify-between text-xs text-gray-500 font-mono mb-8">
           <span>0%</span>
           <span>{progress}%</span>
           <span>100%</span>
        </div>

        {/* Console logs */}
        <div className="w-full bg-black/50 border border-gray-800 rounded-lg p-4 text-left h-40 overflow-y-auto font-mono text-xs">
          {messages.map((msg, idx) => (
            <div key={idx} className="flex items-start space-x-2 mb-2 text-gray-400 animate-fade-in">
              <span className="text-green-500">{'>'}</span>
              <span>{msg}</span>
            </div>
          ))}
          <div className="flex items-center space-x-2 text-gray-500 animate-pulse mt-2">
            <span className="text-green-500">{'>'}</span>
            <span className="w-2 h-4 bg-gray-500"></span>
          </div>
        </div>

      </div>
    </div>
  );
}
