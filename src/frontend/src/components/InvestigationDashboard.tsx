import React from 'react';
import { CytoscapeGraph } from './CytoscapeGraph';
import { mockInvestigationData } from '../mockData';
import { ShieldAlert, AlertTriangle, CheckCircle2, Clock, Activity } from 'lucide-react';

interface InvestigationDashboardProps {
  onBack: () => void;
}

export function InvestigationDashboard({ onBack }: InvestigationDashboardProps) {
  const data = mockInvestigationData;

  return (
    <div className="min-h-screen bg-[#0e0e0e] text-gray-100 flex flex-col font-sans w-full">
      {/* Header */}
      <header className="h-16 border-b border-gray-800/80 bg-[#121212] flex items-center justify-between px-6 shrink-0 shadow-md z-10">
        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-2">
            <ShieldAlert className="w-6 h-6 text-bob-orange" />
            <div className="flex space-x-1 items-center leading-none">
                <span className="text-xl font-bold tracking-tight text-white">Fraud</span>
                <span className="text-xl font-light tracking-tight text-ibm-blue">Graph</span>
            </div>
          </div>
          <div className="h-6 w-px bg-gray-800"></div>
          <h2 className="text-sm font-semibold tracking-wide text-gray-300">
            Case: {data.case_id}
          </h2>
        </div>
        <button 
          onClick={onBack}
          className="text-xs font-semibold tracking-wider text-gray-400 hover:text-white transition-colors"
        >
          CLOSE CASE
        </button>
      </header>

      {/* Main Workspace */}
      <div className="flex flex-1 overflow-hidden">
        
        {/* Left Side: Graph Area */}
        <div className="flex-1 flex flex-col min-w-0 bg-[#0e0e0e] relative">
          
          <div className="absolute top-4 left-4 z-10 bg-[#161616]/90 backdrop-blur border border-gray-800 p-4 rounded-xl shadow-xl max-w-sm">
            <h3 className="text-sm font-bold text-white flex items-center mb-1">
               <Activity className="w-4 h-4 text-ibm-blue mr-2" />
               Entity Relationship Graph
            </h3>
            <p className="text-xs text-gray-400">
               Automatically mapped from {data.entities.length} entities and {data.relationships.length} connections.
            </p>
          </div>

          {/* Cytoscape Container */}
          <div className="flex-1 relative z-0">
             <CytoscapeGraph entities={data.entities} relationships={data.relationships} />
          </div>

          {/* Timeline Bottom Bar */}
          <div className="h-48 border-t border-gray-800/80 bg-[#161616] shrink-0 p-4 overflow-y-auto">
             <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-4 flex items-center">
                <Clock className="w-4 h-4 mr-2" />
                Event Timeline
             </h3>
             <div className="space-y-3">
               {data.timeline.map((event, i) => (
                 <div key={event.id} className="flex items-start">
                   <div className="flex flex-col items-center mr-3 mt-1">
                     <div className="w-2 h-2 rounded-full bg-ibm-blue"></div>
                     {i !== data.timeline.length - 1 && <div className="w-px h-full bg-gray-700 mt-1"></div>}
                   </div>
                   <div>
                     <span className="text-[10px] font-mono text-gray-400/80">{new Date(event.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
                     <p className="text-sm font-semibold text-gray-200 mt-0.5">{event.event_type}</p>
                     <p className="text-xs text-gray-400 mt-0.5">{event.description}</p>
                   </div>
                 </div>
               ))}
             </div>
          </div>

        </div>

        {/* Right Side: Bob AI Analysis Panel */}
        <div className="w-96 border-l border-gray-800/80 bg-[#121212] shrink-0 flex flex-col overflow-y-auto shadow-[-10px_0_30px_rgba(0,0,0,0.5)] z-20">
          
          <div className="p-6 border-b border-gray-800/80 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-bob-orange/10 via-[#121212] to-[#121212]">
            <div className="flex items-center space-x-2 mb-4">
              <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
              <h2 className="text-xs font-bold uppercase tracking-widest text-bob-orange">Bob AI Analysis</h2>
            </div>
            <h3 className="text-lg font-bold text-white mb-2">{data.fraud_pattern.name}</h3>
            <p className="text-sm text-gray-400 leading-relaxed">
              {data.fraud_pattern.description}
            </p>
            <div className="mt-4 inline-flex items-center space-x-1 bg-ibm-blue/10 border border-ibm-blue/20 text-ibm-blue px-2 py-1 rounded text-xs font-bold">
               <span>Confidence: {(data.fraud_pattern.confidence * 100).toFixed(0)}%</span>
            </div>
          </div>

          <div className="p-6 border-b border-gray-800/80">
            <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-4">Key Findings</h3>
            <div className="space-y-4">
              {data.findings.map(finding => (
                <div key={finding.id} className="bg-[#1e1e1e] border border-gray-700 rounded-lg p-3">
                   <div className="flex items-center space-x-2 mb-1">
                     {finding.severity === 'CRITICAL' ? (
                       <AlertTriangle className="w-4 h-4 text-red-500" />
                     ) : (
                       <AlertTriangle className="w-4 h-4 text-yellow-500" />
                     )}
                     <span className="text-xs font-bold text-gray-200">{finding.title}</span>
                   </div>
                   <p className="text-xs text-gray-400 pl-6">{finding.description}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="p-6">
            <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-4">Recommended Actions</h3>
            <div className="space-y-3">
              {data.recommendations.map(rec => (
                <div key={rec.id} className="bg-ibm-dark border-l-2 border-bob-orange p-3">
                   <div className="flex items-start">
                     <CheckCircle2 className="w-4 h-4 text-bob-orange mr-2 shrink-0 mt-0.5" />
                     <div>
                       <p className="text-sm font-semibold text-white">{rec.action}</p>
                       <p className="text-xs text-gray-500 mt-1">{rec.rationale}</p>
                     </div>
                   </div>
                </div>
              ))}
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}
