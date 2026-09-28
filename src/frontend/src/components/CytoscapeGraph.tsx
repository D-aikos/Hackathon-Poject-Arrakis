import React, { useEffect, useRef } from 'react';
import cytoscape from 'cytoscape';

interface CytoscapeGraphProps {
  entities: any[];
  relationships: any[];
}

export function CytoscapeGraph({ entities, relationships }: CytoscapeGraphProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    // Convert our schema to Cytoscape elements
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

    const cy = cytoscape({
      container: containerRef.current,
      elements: elements,
      style: [
        {
          selector: 'node',
          style: {
            'label': 'data(label)',
            'color': '#fff',
            'font-size': '12px',
            'text-valign': 'bottom',
            'text-halign': 'center',
            'text-margin-y': 6,
            'background-color': '#393939',
            'border-width': 2,
            'border-color': '#0f62fe',
            'width': 40,
            'height': 40,
          }
        },
        {
          selector: 'node[type="PERSON"]',
          style: {
            'background-color': '#f26622',
            'border-color': '#da5b1e'
          }
        },
        {
          selector: 'node[type="ACCOUNT"]',
          style: {
            'background-color': '#198038',
            'border-color': '#0e6027'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 2,
            'line-color': '#525252',
            'target-arrow-color': '#525252',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'label': 'data(label)',
            'font-size': '10px',
            'color': '#a8a8a8',
            'text-rotation': 'autorotate',
            'text-margin-y': -10,
          }
        }
      ],
      layout: {
        name: 'cose',
        padding: 50,
        animate: true,
        idealEdgeLength: 100,
      }
    });

    return () => {
      cy.destroy();
    };
  }, [entities, relationships]);

  return <div ref={containerRef} className="w-full h-full" />;
}
