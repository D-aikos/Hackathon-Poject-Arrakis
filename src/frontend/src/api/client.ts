const BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

export const apiClient = {
  submitCase: async (payload: any) => {
    const res = await fetch(`${BASE_URL}/api/cases`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Failed to submit case');
    return res.json();
  },

  getCaseStatus: async (caseId: string) => {
    const res = await fetch(`${BASE_URL}/api/cases/${caseId}/status`);
    if (!res.ok) throw new Error('Failed to fetch status');
    return res.json();
  },

  getCaseData: async (caseId: string) => {
    const res = await fetch(`${BASE_URL}/api/cases/${caseId}/investigation`);
    if (!res.ok) throw new Error('Failed to fetch case data');
    return res.json();
  },

  getCaseReport: async (caseId: string) => {
    const res = await fetch(`${BASE_URL}/api/cases/${caseId}/report?format=json`);
    if (!res.ok) throw new Error('Failed to fetch case report');
    return res.json();
  }
};
