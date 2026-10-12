const BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

export const apiClient = {
  submitCase: async (_payload: any) => {
    // We are simulating the entire flow here since the frontend UI uploads files,
    // but we don't have the backend /evidence/upload ready for arbitrary files yet.
    // Instead we just call POST /api/cases/demo to generate the demo case and return it.
    
    // In a fully integrated flow we would do:
    // const params = new URLSearchParams({ name: payload.caseName, description: payload.caseDescription });
    // const res = await fetch(`${BASE_URL}/api/cases/?${params}`, { method: 'POST' });
    
    const res = await fetch(`${BASE_URL}/api/cases/demo`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    });
    
    if (!res.ok) throw new Error('Failed to submit case');
    const caseData = await res.json();
    
    // Start investigation immediately
    const invRes = await fetch(`${BASE_URL}/api/cases/${caseData.case_id}/investigate?force=true`, {
      method: 'POST'
    });
    if (!invRes.ok) throw new Error('Failed to start investigation');
    
    return { case_id: caseData.case_id };
  },

  getCaseStatus: async (caseId: string) => {
    const res = await fetch(`${BASE_URL}/api/cases/${caseId}/status`);
    if (!res.ok) throw new Error('Failed to fetch status');
    const data = await res.json();
    
    // Calculate a 0-100 progress based on steps
    let progress = 0;
    if (data.status === 'COMPLETED') {
      progress = 100;
    } else if (data.steps && data.steps.length > 0) {
      let completedSteps = data.steps.filter((s: any) => s.state === 'DONE').length;
      let runningSteps = data.steps.filter((s: any) => s.state === 'RUNNING').length;
      progress = Math.floor(((completedSteps + (runningSteps * 0.5)) / data.steps.length) * 100);
    } else {
      progress = 5;
    }

    return {
      status: data.status,
      progress,
      current_step: data.current_step
    };
  },

  getCaseData: async (caseId: string) => {
    const res = await fetch(`${BASE_URL}/api/cases/${caseId}/investigation`);
    if (!res.ok) throw new Error('Failed to fetch case data');
    return res.json();
  },

  getCaseReport: async (caseId: string) => {
    const res = await fetch(`${BASE_URL}/api/cases/${caseId}/report?format=markdown`);
    if (!res.ok) throw new Error('Failed to fetch case report');
    return res.json();
  },

  explainRelationship: async (caseId: string, relationshipId: string) => {
    const res = await fetch(`${BASE_URL}/api/cases/${caseId}/explain?relationship_id=${encodeURIComponent(relationshipId)}`);
    if (!res.ok) throw new Error('Failed to fetch explanation');
    return res.json();
  }
};
