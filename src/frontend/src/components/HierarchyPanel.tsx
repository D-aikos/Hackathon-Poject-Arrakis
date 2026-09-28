import { ChevronDown, ChevronRight, UserCircle } from 'lucide-react';
import { useState } from 'react';

interface HierarchyNode {
  id: string;
  entity_id: string;
  role: string;
  parent_entity_id: string | null;
  confidence: number;
  rationale: string;
}

interface HierarchyPanelProps {
  nodes: HierarchyNode[];
  entities: any[];
}

export function HierarchyPanel({ nodes, entities }: HierarchyPanelProps) {
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});

  const toggle = (id: string) => {
    setExpanded(prev => ({ ...prev, [id]: !prev[id] }));
  };

  // Build tree
  const tree = nodes.filter(n => !n.parent_entity_id);
  const getChildren = (parentId: string) => nodes.filter(n => n.parent_entity_id === parentId);

  const getEntityName = (entityId: string) => {
    const e = entities.find(e => e.id === entityId);
    return e ? e.value : entityId;
  };

  const renderNode = (node: HierarchyNode, depth: number) => {
    const children = getChildren(node.entity_id);
    const hasChildren = children.length > 0;
    const isExpanded = expanded[node.id] !== false;

    return (
      <div key={node.id} className="flex flex-col mt-2" style={{ paddingLeft: `${depth * 16}px` }}>
        <div 
          className="flex items-start bg-[#1a1a1a] border border-gray-800 rounded-md p-2 hover:border-gray-600 transition-colors cursor-pointer"
          onClick={() => toggle(node.id)}
        >
          <div className="mr-2 mt-0.5">
            {hasChildren ? (
              isExpanded ? <ChevronDown className="w-4 h-4 text-gray-400" /> : <ChevronRight className="w-4 h-4 text-gray-400" />
            ) : (
              <div className="w-4 h-4" />
            )}
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex justify-between items-center mb-1">
              <span className="text-sm font-medium text-gray-200">{getEntityName(node.entity_id)}</span>
              <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${node.role === 'COORDINATOR' ? 'bg-red-500/20 text-red-400' : 'bg-orange-500/20 text-orange-400'}`}>
                SUSPECTED {node.role}
              </span>
            </div>
            {isExpanded && (
              <p className="text-xs text-gray-400 leading-relaxed mt-1 border-t border-gray-800/60 pt-1">
                {node.rationale} <span className="text-ibm-blue font-medium ml-1">{(node.confidence * 100).toFixed(0)}% confidence</span>
              </p>
            )}
          </div>
        </div>
        
        {hasChildren && isExpanded && (
          <div className="flex flex-col relative before:absolute before:left-[11px] before:top-0 before:bottom-2 before:w-px before:bg-gray-800">
            {children.map(child => renderNode(child, 1))}
          </div>
        )}
      </div>
    );
  };

  if (!nodes || nodes.length === 0) return null;

  return (
    <div className="p-6 border-b border-gray-800/80">
      <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-4 flex items-center">
        <UserCircle className="w-4 h-4 mr-2" /> Suspected Hierarchy
      </h3>
      <div className="space-y-1">
        {tree.map(rootNode => renderNode(rootNode, 0))}
      </div>
    </div>
  );
}
