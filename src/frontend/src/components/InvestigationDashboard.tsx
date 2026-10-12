import { CytoscapeGraph } from './CytoscapeGraph';
import { Link } from 'react-router-dom';
import { ShieldAlert, AlertTriangle, CheckCircle2, Clock, Activity, FileText, Database } from 'lucide-react';
import { HierarchyPanel } from './HierarchyPanel';
import { EvidenceDrawer } from './EvidenceDrawer';
import { EntityDetailPanel } from './EntityDetailPanel';
import { RelationshipDetailPanel } from './RelationshipDetailPanel';
import { ExplainPanel } from './ExplainPanel';
import { useState } from 'react';

interface InvestigationDashboardProps {
  data: any;
  onBack: () => void;
}

export function InvestigationDashboard({ data, onBack }: InvestigationDashboardProps) {
  const [selectedEvidenceId, setSelectedEvidenceId] = useState<string | null>(null);
  const [selectedEntityId, setSelectedEntityId] = useState<string | null>(null);
  const [selectedRelationshipId, setSelectedRelationshipId] = useState<string | null>(null);
  const [selectedExplainId, setSelectedExplainId] = useState<string | null>(null);
  const [sidebarTab, setSidebarTab] = useState<'overview' | 'findings' | 'hierarchy' | 'actions'>('overview');

  const getEvidence = (id: string) => {
    const ev = data.evidence?.find((e: any) => e.evidence_id === id || e.id === id);
    if (!ev) return null;
    return {
      id: ev.evidence_id || ev.id,
      source_file: ev.source_file,
      source_row: ev.source_row,
      attributes: ev.attributes || {},
      raw: typeof ev.raw === 'string' ? ev.raw : JSON.stringify(ev.raw, null, 2),
      timestamp: ev.timestamp
    };
  };

  const selectedEntity = data.entities.find((e: any) => e.id === selectedEntityId);
  const selectedRelationship = data.relationships.find((r: any) => r.id === selectedRelationshipId);

  return (
    <div className="min-h-screen bg-[#0e0e0e] text-gray-100 flex flex-col font-sans w-full">
      {/* Header */}
      <header className="h-16 border-b border-gray-800/80 bg-[#121212] flex items-center justify-between px-6 shrink-0 shadow-md z-10">
        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-2">
            <ShieldAlert className="w-6 h-6 text-gemini-orange" />
            <div className="flex flex-col justify-center">
                <span className="text-xl font-black tracking-[0.15em] text-transparent bg-clip-text bg-gradient-to-r from-white to-gray-400 leading-none">ARRAKIS</span>
                <span className="text-[9px] text-ibm-blue font-bold tracking-[0.2em] uppercase mt-1">Intelligence Platform</span>
            </div>
          </div>
          <div className="h-6 w-px bg-gray-800"></div>
          <h2 className="text-sm font-semibold tracking-wide text-gray-300">
            Case: {data.case_id}
          </h2>
        </div>
        <div className="flex items-center space-x-6">
          <Link 
            to={`/dashboard/${data.case_id}/brief`} 
            className="flex items-center bg-[#1e1e1e] hover:bg-[#2a2a2a] border border-gray-700 px-3 py-1.5 rounded text-xs font-medium text-gray-300 transition-colors"
          >
            <FileText className="w-3.5 h-3.5 mr-1.5" />
            Case Brief
          </Link>
          <button 
            onClick={onBack}
            className="text-xs font-semibold tracking-wider text-gray-400 hover:text-white transition-colors"
          >
            CLOSE CASE
          </button>
        </div>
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

          <div className="flex-1 relative z-0">
             <CytoscapeGraph 
               entities={data.entities} 
               relationships={data.relationships} 
               onNodeClick={(id) => { setSelectedEntityId(id); setSelectedRelationshipId(null); setSelectedExplainId(null); }}
               onEdgeClick={(id) => { setSelectedRelationshipId(id); setSelectedEntityId(null); setSelectedExplainId(null); }}
             />
             {selectedEntity && (
               <EntityDetailPanel 
                 entity={selectedEntity} 
                 relationships={data.relationships} 
                 onClose={() => setSelectedEntityId(null)} 
               />
             )}
             {selectedRelationship && !selectedExplainId && (
               <RelationshipDetailPanel 
                 relationship={selectedRelationship} 
                 onClose={() => setSelectedRelationshipId(null)} 
                 onExplain={(id) => setSelectedExplainId(id)}
               />
             )}
             {selectedExplainId && (
               <ExplainPanel 
                 caseId={data.case_id}
                 relationshipId={selectedExplainId}
                 onClose={() => setSelectedExplainId(null)}
                 onViewEvidence={(id) => setSelectedEvidenceId(id)}
               />
             )}
          </div>

          {/* Timeline Bottom Bar */}
          <div className="h-48 border-t border-gray-800/80 bg-[#161616] shrink-0 p-4 overflow-y-auto">
             <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-4 flex items-center">
                <Clock className="w-4 h-4 mr-2" />
                Event Timeline
             </h3>
             <div className="space-y-3">
               {data.timeline.map((event: any, i: number) => (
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

        {/* Right Side: Gemini AI Analysis Panel */}
        <div className="w-[450px] border-l border-gray-800/80 bg-[#121212] shrink-0 flex flex-col shadow-[-10px_0_30px_rgba(0,0,0,0.5)] z-20">
          
          <div className="flex items-center space-x-2 px-6 py-4 border-b border-gray-800/80 bg-[#161616]">
            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse shadow-[0_0_8px_rgba(34,197,94,0.6)]"></span>
            <h2 className="text-xs font-bold uppercase tracking-widest text-gemini-orange flex-1">Gemini AI Agent</h2>
          </div>

          {/* Tabs */}
          <div className="flex border-b border-gray-800/80 bg-[#0e0e0e] px-2 pt-2">
            {[
              { id: 'overview', label: 'Pattern' },
              { id: 'findings', label: 'Findings', badge: data.findings.length },
              { id: 'hierarchy', label: 'Network' },
              { id: 'actions', label: 'Actions', badge: data.recommendations.length }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setSidebarTab(tab.id as any)}
                className={`flex-1 pb-2 pt-1 text-xs font-bold tracking-wider uppercase border-b-2 transition-all ${
                  sidebarTab === tab.id 
                    ? 'border-ibm-blue text-white bg-ibm-blue/5' 
                    : 'border-transparent text-gray-500 hover:text-gray-300 hover:bg-gray-800/50'
                }`}
              >
                {tab.label}
                {tab.badge !== undefined && (
                  <span className={`ml-1.5 px-1.5 py-0.5 rounded-full text-[9px] ${
                    sidebarTab === tab.id ? 'bg-ibm-blue text-white' : 'bg-gray-800 text-gray-400'
                  }`}>
                    {tab.badge}
                  </span>
                )}
              </button>
            ))}
          </div>

          {/* Scrollable Tab Content */}
          <div className="flex-1 overflow-y-auto">
            {sidebarTab === 'overview' && (
              <div className="p-6 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-gemini-orange/10 via-[#121212] to-[#121212] min-h-full">
                <h3 className="text-xl font-black tracking-wide text-white mb-3">{data.fraud_pattern.name}</h3>
                <p className="text-sm text-gray-300 leading-relaxed bg-[#1a1a1a] p-4 rounded-lg border border-gray-800/50 shadow-inner">
                  {data.fraud_pattern.description}
                </p>
                <div className="mt-6 inline-flex items-center space-x-2 bg-ibm-blue/10 border border-ibm-blue/30 text-ibm-blue px-3 py-1.5 rounded-md text-xs font-bold">
                   <Activity className="w-4 h-4" />
                   <span>Confidence Score: {(data.fraud_pattern.confidence * 100).toFixed(0)}%</span>
                </div>
              </div>
            )}

            {sidebarTab === 'findings' && (
              <div className="p-6">
                <div className="space-y-4">
                  {data.findings.length === 0 ? (
                    <div className="text-center py-10 text-gray-500 text-sm">No findings detected.</div>
                  ) : data.findings.map((finding: any) => (
                    <div key={finding.id} className="bg-[#181818] border border-gray-700/80 rounded-xl p-4 shadow-sm hover:border-gray-500 transition-colors">
                       <div className="flex items-start space-x-3 mb-2">
                         {finding.severity === 'CRITICAL' ? (
                           <AlertTriangle className="w-5 h-5 text-red-500 shrink-0" />
                         ) : (
                           <AlertTriangle className="w-5 h-5 text-yellow-500 shrink-0" />
                         )}
                         <span className="text-sm font-bold text-gray-100 leading-tight">{finding.title}</span>
                       </div>
                       <p className="text-sm text-gray-400 pl-8 mb-3 leading-relaxed">{finding.description}</p>
                       <div className="pl-8 flex flex-wrap gap-2">
                         {finding.evidence_ids?.map((evId: string) => (
                           <button 
                             key={evId}
                             onClick={() => setSelectedEvidenceId(evId)}
                             className="inline-flex items-center space-x-1.5 bg-gray-800/80 hover:bg-gray-700 text-gray-300 px-2 py-1 rounded text-[10px] font-mono transition-colors border border-gray-700"
                           >
                             <Database className="w-3 h-3 text-ibm-blue" />
                             <span>{evId}</span>
                           </button>
                         ))}
                       </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {sidebarTab === 'hierarchy' && (
              <div className="p-2">
                <HierarchyPanel nodes={data.hierarchy?.nodes || []} entities={data.entities || []} />
              </div>
            )}

            {sidebarTab === 'actions' && (
              <div className="p-6">
                <div className="space-y-4">
                  {data.recommendations.length === 0 ? (
                    <div className="text-center py-10 text-gray-500 text-sm">No recommended actions.</div>
                  ) : data.recommendations.map((rec: any) => (
                    <div key={rec.id} className="bg-[#1a1a1a] border-l-4 border-gemini-orange rounded-r-xl p-4 shadow-sm">
                       <div className="flex items-start">
                         <CheckCircle2 className="w-5 h-5 text-gemini-orange mr-3 shrink-0 mt-0.5" />
                         <div>
                           <p className="text-sm font-bold text-gray-100">{rec.action}</p>
                           <p className="text-sm text-gray-400 mt-2 leading-relaxed bg-[#141414] p-3 rounded border border-gray-800">{rec.rationale}</p>
                         </div>
                       </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

        </div>
      </div>
      
      <EvidenceDrawer 
        evidence={selectedEvidenceId ? getEvidence(selectedEvidenceId) : null} 
        onClose={() => setSelectedEvidenceId(null)} 
      />
    </div>
  );
}
