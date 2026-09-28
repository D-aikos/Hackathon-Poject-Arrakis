import { X, Zap, Database } from 'lucide-react';

interface ExplainPanelProps {
  relationshipId: string;
  onClose: () => void;
  onViewEvidence: (id: string) => void;
}

export function ExplainPanel({ relationshipId: _relationshipId, onClose, onViewEvidence }: ExplainPanelProps) {
  return (
    <div className="absolute top-4 right-4 w-96 bg-[#161616]/95 backdrop-blur-xl border border-ibm-blue/30 rounded-xl shadow-[0_0_40px_rgba(15,98,254,0.15)] z-30 flex flex-col">
      <div className="flex items-center justify-between p-4 border-b border-gray-800">
        <div className="flex items-center space-x-2">
          <Zap className="w-4 h-4 text-ibm-blue" />
          <h3 className="text-sm font-bold text-white tracking-wider">AI Explainability</h3>
        </div>
        <button onClick={onClose} className="text-gray-500 hover:text-white transition-colors">
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="p-5 flex flex-col space-y-5">
        <div>
          <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-2">Bob AI Narrative</h4>
          <p className="text-sm text-gray-200 leading-relaxed bg-[#1e1e1e] border border-gray-700 p-3 rounded-lg">
            This connection was inferred because <span className="text-bob-orange font-medium">p2</span> and <span className="text-bob-orange font-medium">acc2</span> both accessed the network using a shared IP address (<span className="text-ibm-blue">192.0.2.14</span>) within 5 minutes of a SIM reissue. The rapid sequence strongly indicates a coordinated account takeover.
          </p>
        </div>

        <div>
          <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">Evidence Chain</h4>
          <div className="space-y-3 relative before:absolute before:inset-y-0 before:left-3 before:w-0.5 before:bg-gray-800">
            <div className="relative pl-8">
              <div className="absolute left-2 top-1.5 w-2 h-2 rounded-full bg-ibm-blue"></div>
              <div className="bg-[#1a1a1a] border border-gray-700 rounded p-2">
                <span className="text-xs font-medium text-gray-300">SIM Reissue detected</span>
                <button onClick={() => onViewEvidence('ev1')} className="flex items-center mt-1 text-[10px] text-ibm-blue font-bold hover:underline">
                  <Database className="w-3 h-3 mr-1" /> View source record
                </button>
              </div>
            </div>
            
            <div className="relative pl-8">
              <div className="absolute left-2 top-1.5 w-2 h-2 rounded-full bg-gray-600"></div>
              <div className="bg-[#1a1a1a] border border-gray-700 rounded p-2">
                <span className="text-xs font-medium text-gray-300">Suspicious Login</span>
              </div>
            </div>

            <div className="relative pl-8">
              <div className="absolute left-2 top-1.5 w-2 h-2 rounded-full bg-bob-orange"></div>
              <div className="bg-[#1a1a1a] border border-gray-700 rounded p-2">
                <span className="text-xs font-medium text-gray-300">Immediate Transfer Initiated</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
