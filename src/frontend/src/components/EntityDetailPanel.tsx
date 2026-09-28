import { X, Network, FileText } from 'lucide-react';

interface EntityDetailPanelProps {
  entity: any;
  relationships: any[];
  onClose: () => void;
}

export function EntityDetailPanel({ entity, relationships, onClose }: EntityDetailPanelProps) {
  if (!entity) return null;

  const connectedRelationships = relationships.filter(
    r => r.source_entity_id === entity.id || r.target_entity_id === entity.id
  );

  return (
    <div className="absolute top-4 right-4 w-80 bg-[#121212]/95 backdrop-blur-md border border-gray-800 rounded-xl shadow-2xl z-20 flex flex-col max-h-[80vh]">
      <div className="flex items-center justify-between p-4 border-b border-gray-800">
        <div className="flex items-center space-x-2">
          <Network className="w-4 h-4 text-ibm-blue" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">Entity Details</h3>
        </div>
        <button onClick={onClose} className="text-gray-500 hover:text-white transition-colors">
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="p-4 overflow-y-auto flex-1">
        <div className="mb-4">
          <span className="text-[10px] uppercase font-bold tracking-widest text-gray-500">{entity.type}</span>
          <h2 className="text-lg font-bold text-gray-200 mt-0.5">{entity.value}</h2>
          {entity.attributes?.role && (
            <div className={`mt-2 inline-block px-2 py-0.5 rounded text-[10px] font-bold ${
              entity.attributes.role === 'COORDINATOR' ? 'bg-red-500/20 text-red-400' : 'bg-orange-500/20 text-orange-400'
            }`}>
              {entity.attributes.role}
            </div>
          )}
        </div>

        <div className="mb-6">
          <h4 className="text-xs font-bold text-gray-500 uppercase mb-2">Attributes</h4>
          <div className="bg-[#1e1e1e] rounded-md p-3 space-y-2 border border-gray-800">
            {Object.entries(entity.attributes || {}).filter(([k]) => k !== 'role').map(([key, val]) => (
              <div key={key} className="flex flex-col">
                <span className="text-[10px] text-gray-500 uppercase">{key}</span>
                <span className="text-sm font-mono text-gray-300">{String(val)}</span>
              </div>
            ))}
            {Object.keys(entity.attributes || {}).length === 0 && (
              <span className="text-xs text-gray-500">No additional attributes.</span>
            )}
          </div>
        </div>

        <div>
          <h4 className="text-xs font-bold text-gray-500 uppercase mb-2">Connections ({connectedRelationships.length})</h4>
          <div className="space-y-2">
            {connectedRelationships.map(r => {
              const isSource = r.source_entity_id === entity.id;
              const otherId = isSource ? r.target_entity_id : r.source_entity_id;
              return (
                <div key={r.id} className="flex flex-col p-2 bg-[#1a1a1a] rounded border border-gray-800/60 hover:border-gray-600 transition-colors cursor-pointer">
                  <span className="text-[10px] font-bold text-ibm-blue">{isSource ? 'OUT:' : 'IN:'} {r.relationship_type}</span>
                  <span className="text-xs text-gray-300 font-mono mt-0.5 truncate">{otherId}</span>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
