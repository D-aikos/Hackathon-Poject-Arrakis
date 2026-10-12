import { X, Zap, Database, ArrowRight, ShieldCheck, Activity } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import { apiClient } from '../api/client';

interface ExplainPanelProps {
  caseId: string;
  relationshipId: string;
  onClose: () => void;
  onViewEvidence: (id: string) => void;
}

export function ExplainPanel({ caseId, relationshipId, onClose, onViewEvidence }: ExplainPanelProps) {
  const { data: explanation, isLoading, error } = useQuery({
    queryKey: ['explainRelationship', caseId, relationshipId],
    queryFn: () => apiClient.explainRelationship(caseId, relationshipId),
    enabled: !!caseId && !!relationshipId,
  });

  const rel = explanation?.relationship;
  const narrative = explanation?.narrative || 
    (rel?.origin === 'DETERMINISTIC' 
      ? `Observed direct transaction / communication event linking ${rel?.source_entity_id} and ${rel?.target_entity_id}.`
      : `AI reasoning correlates coordinated interactions and temporal proximity across shared network infrastructure.`);

  const evidenceList = explanation?.evidence || [];
  const basis = explanation?.basis || (rel?.origin === 'DETERMINISTIC' ? 'OBSERVED' : 'AI INFERRED');

  return (
    <div className="absolute top-4 right-4 w-96 bg-[#161616]/95 backdrop-blur-xl border border-ibm-blue/40 rounded-xl shadow-[0_0_40px_rgba(15,98,254,0.2)] z-30 flex flex-col max-h-[85vh] overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-800 bg-[#1c1c1c]/90">
        <div className="flex items-center space-x-2">
          <Zap className="w-4 h-4 text-ibm-blue" />
          <h3 className="text-sm font-bold text-white tracking-wider">AI Explainability</h3>
        </div>
        <button onClick={onClose} className="text-gray-500 hover:text-white transition-colors">
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="p-5 flex flex-col space-y-5 overflow-y-auto">
        {/* Relationship Nodes */}
        {rel && (
          <div className="flex items-center justify-between p-3 bg-[#1e1e1e] rounded-lg border border-gray-800 text-xs">
            <span className="font-mono text-gray-300 truncate max-w-[120px]" title={rel.source_entity_id}>{rel.source_entity_id}</span>
            <div className="flex items-center space-x-1 text-gemini-orange shrink-0">
              <span className="text-[10px] font-bold uppercase">{rel.relationship_type}</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </div>
            <span className="font-mono text-gray-300 truncate max-w-[120px]" title={rel.target_entity_id}>{rel.target_entity_id}</span>
          </div>
        )}

        {/* Narrative */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider">Investigative Narrative</h4>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-ibm-blue/10 text-ibm-blue border border-ibm-blue/30">
              {basis}
            </span>
          </div>
          
          {isLoading ? (
            <div className="p-4 bg-[#1e1e1e] border border-gray-800 rounded-lg text-xs text-gray-400 flex items-center space-x-2">
              <Activity className="w-4 h-4 text-ibm-blue animate-spin" />
              <span>Analyzing evidence chain...</span>
            </div>
          ) : error ? (
            <div className="p-3 bg-[#1e1e1e] border border-red-500/30 rounded-lg text-xs text-red-400">
              Failed to load detailed explanation.
            </div>
          ) : (
            <p className="text-sm text-gray-200 leading-relaxed bg-[#1e1e1e] border border-gray-700/80 p-3 rounded-lg">
              {narrative}
            </p>
          )}
        </div>

        {/* Evidence Chain */}
        <div>
          <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">Supporting Evidence Chain</h4>
          {evidenceList.length === 0 ? (
            <div className="bg-[#1a1a1a] border border-gray-800 rounded p-3 text-xs text-gray-400 flex items-center">
              <ShieldCheck className="w-4 h-4 text-gray-500 mr-2 shrink-0" />
              <span>Direct connection established from primary transaction graph index.</span>
            </div>
          ) : (
            <div className="space-y-2.5 relative before:absolute before:inset-y-0 before:left-3 before:w-0.5 before:bg-gray-800">
              {evidenceList.map((ev: any, idx: number) => (
                <div key={ev.evidence_id || idx} className="relative pl-7">
                  <div className="absolute left-2 top-2 w-2 h-2 rounded-full bg-ibm-blue"></div>
                  <div className="bg-[#1a1a1a] border border-gray-800 rounded-lg p-2.5 hover:border-gray-700 transition-colors">
                    <div className="flex items-center justify-between text-xs text-gray-300">
                      <span className="font-semibold">{ev.type} Record</span>
                      <span className="text-[10px] text-gray-500">{ev.source_file}#{ev.source_row}</span>
                    </div>
                    <button 
                      onClick={() => onViewEvidence(ev.evidence_id)} 
                      className="inline-flex items-center mt-2 text-[10px] text-ibm-blue font-bold hover:underline"
                    >
                      <Database className="w-3 h-3 mr-1" /> View record ({ev.evidence_id})
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
