import { http, HttpResponse, delay } from 'msw';
import { mockInvestigationData } from '../mockData';

// Simulated DB for polling
const caseStatusDb: Record<string, number> = {};

export const handlers = [
  // 1. Submit Case
  http.post('/api/cases', async () => {
    await delay(1000);
    return HttpResponse.json({ case_id: 'CASE-10293', status: 'PROCESSING' }, { status: 201 });
  }),

  // 2. Poll Status
  http.get('/api/cases/:id/status', async ({ params }) => {
    const { id } = params;
    await delay(500);

    const count = caseStatusDb[id as string] || 0;
    caseStatusDb[id as string] = count + 1;

    let status = 'PENDING';
    let progress = 15;

    if (count >= 5) {
      status = 'COMPLETED';
      progress = 100;
    } else if (count >= 2) {
      status = 'ANALYZING';
      progress = 45 + (count * 10);
    }

    return HttpResponse.json({ status, progress });
  }),

  // 3. Fetch Investigation Data
  http.get('/api/cases/:id/investigation', async () => {
    await delay(1000);
    return HttpResponse.json(mockInvestigationData);
  }),

  // 4. Fetch Report
  http.get('/api/cases/:id/report', async () => {
    await delay(1500);
    return HttpResponse.json({
      case_id: 'CASE-10293',
      generated_at: new Date().toISOString(),
      markdown: `# Investigative Case Brief\n\n## Executive Summary\nGemini AI has analyzed 450 records and found a severe SIM Swap pattern.\n\n## Hierarchy\n- **Suspected Coordinator:** PER-001\n- **Mule:** PER-002\n\n## Recommendations\n1. Freeze Account ACC-101 immediately.\n2. Subpoena IP logs from 203.0.113.45.`,
      sections: []
    });
  }),
];
