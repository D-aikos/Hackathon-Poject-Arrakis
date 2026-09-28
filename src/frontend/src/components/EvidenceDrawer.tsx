import { X, FileText, Database, Clock } from 'lucide-react';

interface EvidenceItem {
  id: string;
  source_file: string;
  source_row: number;
  attributes: Record<string, string>;
  raw: string;
  timestamp: string;
}

interface EvidenceDrawerProps {
  evidence: EvidenceItem | null;
  onClose: () => void;
}

export function EvidenceDrawer({ evidence, onClose }: EvidenceDrawerProps) {
  if (!evidence) return null;

  return (
    <>
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-black/60 z-40 backdrop-blur-sm transition-opacity"
        onClick={onClose}
      />
      
      {/* Drawer */}
      <div className="fixed inset-y-0 right-0 w-full max-w-md bg-[#121212] shadow-2xl z-50 border-l border-gray-800 transform transition-transform duration-300 flex flex-col">
        <div className="flex items-center justify-between p-6 border-b border-gray-800/80 bg-[#161616]">
          <div className="flex items-center text-white font-bold">
            <Database className="w-5 h-5 text-ibm-blue mr-2" />
            Evidence Record
          </div>
          <button 
            onClick={onClose}
            className="text-gray-500 hover:text-white transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6 flex-1 overflow-y-auto">
          <div className="mb-6">
            <span className="inline-block px-2 py-1 bg-gray-800 text-gray-300 rounded text-xs font-mono mb-2">
              ID: {evidence.id}
            </span>
            <div className="flex items-center space-x-4 mt-2">
              <div className="flex items-center text-sm text-gray-400">
                <FileText className="w-4 h-4 mr-1.5" />
                {evidence.source_file} (Row {evidence.source_row})
              </div>
              {evidence.timestamp && (
                <div className="flex items-center text-sm text-gray-400">
                  <Clock className="w-4 h-4 mr-1.5" />
                  {new Date(evidence.timestamp).toUTCString()}
                </div>
              )}
            </div>
          </div>

          <div className="space-y-6">
            <div>
              <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-3">Extracted Attributes</h4>
              <div className="bg-[#1e1e1e] border border-gray-700 rounded-lg overflow-hidden">
                <table className="w-full text-sm text-left">
                  <tbody>
                    {Object.entries(evidence.attributes).map(([key, value], i) => (
                      <tr key={key} className={i !== 0 ? 'border-t border-gray-800' : ''}>
                        <td className="px-4 py-3 font-semibold text-gray-400 w-1/3 bg-[#1a1a1a]">{key}</td>
                        <td className="px-4 py-3 text-gray-200 font-mono">{value}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div>
              <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-3">Raw Source Record</h4>
              <div className="bg-[#0a0a0a] border border-gray-800 rounded-lg p-4 overflow-x-auto">
                <pre className="text-xs font-mono text-gray-300 whitespace-pre-wrap word-break">
                  {evidence.raw}
                </pre>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
