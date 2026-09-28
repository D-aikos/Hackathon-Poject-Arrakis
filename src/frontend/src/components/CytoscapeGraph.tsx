import { useEffect, useRef } from 'react';
import cytoscape from 'cytoscape';

interface CytoscapeGraphProps {
  entities: any[];
  relationships: any[];
  onNodeClick?: (id: string) => void;
  onEdgeClick?: (id: string) => void;
}

export function CytoscapeGraph({ entities, relationships, onNodeClick, onEdgeClick }: CytoscapeGraphProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    const elements = [
      ...entities.map(e => ({
        data: {
          id: e.id,
          label: e.value,
          type: e.type,
          role: e.attributes?.role || 'UNKNOWN'
        },
        classes: e.type.toLowerCase()
      })),
      ...relationships.map(r => ({
        data: {
          id: r.id,
          source: r.source_entity_id,
          target: r.target_entity_id,
          label: r.relationship_type
        }
      }))
    ];

    // High quality SVG icons (Lucide) URL-encoded for Cytoscape background-image
    const iconPerson = `data:image/svg+xml;utf8,%3Csvg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="%23f26622" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"%3E%3Cpath d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"%3E%3C/path%3E%3Ccircle cx="12" cy="7" r="4"%3E%3C/circle%3E%3C/svg%3E`;
    const iconPhone = `data:image/svg+xml;utf8,%3Csvg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="%2378a9ff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"%3E%3Cpath d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"%3E%3C/path%3E%3C/svg%3E`;
    const iconAccount = `data:image/svg+xml;utf8,%3Csvg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="%2342be65" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"%3E%3Crect width="20" height="14" x="2" y="5" rx="2"%3E%3C/rect%3E%3Cline x1="2" x2="22" y1="10" y2="10"%3E%3C/line%3E%3C/svg%3E`;

    const cy = cytoscape({
      container: containerRef.current,
      elements: elements,
      style: [
        {
          selector: 'node',
          style: {
            'label': 'data(label)',
            'color': '#e0e0e0',
            'font-size': '12px',
            'font-family': 'Inter, sans-serif',
            'font-weight': 'normal',
            'text-valign': 'bottom',
            'text-halign': 'center',
            'text-margin-y': 8,
            'shape': 'ellipse',
            'width': 48,
            'height': 48,
            'background-color': '#161616',
            'border-width': 2,
            'border-color': '#333333',
            'text-outline-color': '#0e0e0e',
            'text-outline-width': 3,
            'background-fit': 'cover',
            'background-image-crossorigin': 'anonymous'
          }
        },
        {
          selector: 'node[type="PERSON"]',
          style: {
            'border-color': '#f26622',
            'background-image': iconPerson,
            'background-width': '60%',
            'background-height': '60%',
            'background-color': '#2a1610'
          }
        },
        {
          selector: 'node[type="ACCOUNT"]',
          style: {
            'border-color': '#24a148',
            'background-image': iconAccount,
            'background-width': '60%',
            'background-height': '60%',
            'background-color': '#0d2214'
          }
        },
        {
          selector: 'node[type="PHONE"]',
          style: {
            'border-color': '#0f62fe',
            'background-image': iconPhone,
            'background-width': '60%',
            'background-height': '60%',
            'background-color': '#0f1b29'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 1.5,
            'line-color': '#3a3a3a',
            'target-arrow-color': '#3a3a3a',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'label': 'data(label)',
            'font-size': '10px',
            'font-family': 'Inter, sans-serif',
            'font-weight': 'bold',
            'color': '#9e9e9e',
            'text-rotation': 'autorotate',
            'text-margin-y': -12,
            'text-background-opacity': 1,
            'text-background-color': '#0e0e0e',
            'text-background-padding': '4px',
            'text-background-shape': 'roundrectangle'
          }
        }
      ],
      layout: {
        name: 'cose',
        padding: 50,
        animate: true,
        idealEdgeLength: 200,
        nodeOverlap: 20,
        refresh: 20,
        fit: true,
        randomize: false,
        componentSpacing: 120,
        nodeRepulsion: (_node: any) => 500000,
        edgeElasticity: (_edge: any) => 50,
        nestingFactor: 5,
      }
    });

    cy.on('tap', 'node', (e) => {
      const id = e.target.id();
      if (onNodeClick) onNodeClick(id);
    });

    cy.on('tap', 'edge', (e) => {
      const id = e.target.id();
      if (onEdgeClick) onEdgeClick(id);
    });

    return () => {
      cy.destroy();
    };
  }, [entities, relationships]);

  return <div ref={containerRef} className="w-full h-full" />;
}
