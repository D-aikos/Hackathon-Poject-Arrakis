import { X, Link2, Zap, AlertTriangle } from 'lucide-react';

interface RelationshipDetailPanelProps {
  relationship: any;
  onClose: () => void;
  onExplain: (id: string) => void;
}

export function RelationshipDetailPanel({ relationship, onClose, onExplain }: RelationshipDetailPanelProps) {
  if (!relationship) return null;

  return (
    <div className="absolute top-4 right-4 w-80 bg-[#121212]/95 backdrop-blur-md border border-gray-800 rounded-xl shadow-2xl z-20 flex flex-col">
      <div className="flex items-center justify-between p-4 border-b border-gray-800">
        <div className="flex items-center space-x-2">
          <Link2 className="w-4 h-4 text-bob-orange" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">Connection</h3>
        </div>
        <button onClick={onClose} className="text-gray-500 hover:text-white transition-colors">
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="p-4">
        <div className="flex flex-col items-center justify-center p-3 bg-[#1e1e1e] rounded-lg border border-gray-800 mb-4">
          <span className="text-xs font-mono text-gray-400 truncate max-w-full">{relationship.source_entity_id}</span>
          <div className="flex items-center space-x-2 my-2 w-full justify-center">
            <div className="h-px bg-gray-700 flex-1"></div>
            <span className="text-[10px] font-bold text-bob-orange px-2 py-0.5 bg-bob-orange/10 rounded-full border border-bob-orange/20">
              {relationship.relationship_type}
            </span>
            <div className="h-px bg-gray-700 flex-1"></div>
          </div>
          <span className="text-xs font-mono text-gray-400 truncate max-w-full">{relationship.target_entity_id}</span>
        </div>

        <div className="flex justify-between items-center mb-4 pb-4 border-b border-gray-800/60">
          <div>
            <span className="block text-[10px] text-gray-500 uppercase font-bold">Confidence</span>
            <span className="text-sm font-bold text-white">{(relationship.confidence * 100).toFixed(0)}%</span>
          </div>
          <div>
            <span className="block text-[10px] text-gray-500 uppercase font-bold">Basis</span>
            <span className="text-xs font-semibold text-ibm-blue">{relationship.confidence === 1 ? 'OBSERVED' : 'AI INFERRED'}</span>
          </div>
        </div>

        {relationship.confidence < 1 && (
          <button 
            onClick={() => onExplain(relationship.id)}
            className="w-full py-2.5 bg-ibm-blue/10 hover:bg-ibm-blue/20 text-ibm-blue border border-ibm-blue/30 rounded-lg text-xs font-bold transition-colors flex items-center justify-center shadow-lg shadow-ibm-blue/5"
          >
            <Zap className="w-3.5 h-3.5 mr-1.5" /> Explain this Connection
          </button>
        )}
      </div>
    </div>
  );
}
