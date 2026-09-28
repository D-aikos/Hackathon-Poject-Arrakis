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
            'color': '#ffffff',
            'font-size': '11px',
            'font-family': 'Inter, sans-serif',
            'font-weight': '600',
            'text-valign': 'center',
            'text-halign': 'center',
            'shape': 'roundrectangle',
            'width': 'label',
            'height': 'label',
            'padding': '12px',
            'background-color': '#1f1f1f',
            'border-width': 1.5,
            'border-color': '#333333',
            'text-outline-width': 0,
          }
        },
        {
          selector: 'node[type="PERSON"]',
          style: {
            'background-color': '#2a1610',
            'border-color': '#f26622',
            'color': '#f26622'
          }
        },
        {
          selector: 'node[type="ACCOUNT"]',
          style: {
            'background-color': '#0d2214',
            'border-color': '#24a148',
            'color': '#42be65'
          }
        },
        {
          selector: 'node[type="PHONE"]',
          style: {
            'background-color': '#0f1b29',
            'border-color': '#0f62fe',
            'color': '#78a9ff'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 1.5,
            'line-color': '#4d4d4d',
            'target-arrow-color': '#4d4d4d',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'label': 'data(label)',
            'font-size': '9px',
            'font-family': 'Inter, sans-serif',
            'font-weight': 'bold',
            'color': '#8d8d8d',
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
        idealEdgeLength: 150,
        nodeOverlap: 20,
        refresh: 20,
        fit: true,
        randomize: false,
        componentSpacing: 100,
        nodeRepulsion: (node: any) => 400000,
        edgeElasticity: (edge: any) => 100,
        nestingFactor: 5,
      }
    });

    return () => {
      cy.destroy();
    };
  }, [entities, relationships]);

  return <div ref={containerRef} className="w-full h-full" />;
}
