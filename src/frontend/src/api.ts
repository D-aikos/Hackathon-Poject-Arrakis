import { mockInvestigationData } from './mockData';

// Simulated API delay
const delay = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

export const api = {
  // 1. Submit Case
  submitCase: async (_payload: any): Promise<{ caseId: string }> => {
    await delay(1000);
    return { caseId: 'CASE-10293' }; // Always return the mock case ID for demo
  },

  // 2. Poll Status
  // Simulates a 15-second investigation process.
  // After 15 seconds from submission (or in this mock, based on random chance/state), it returns COMPLETED.
  // We'll use a hacky global timestamp to simulate progression if this was a real app,
  // but for simplicity, we'll just return COMPLETED if enough time passed, or random chance.
  getCaseStatus: async (caseId: string): Promise<{ status: 'PENDING' | 'ANALYZING' | 'COMPLETED', progress: number }> => {
    await delay(500);
    
    // Hacky mock state based on current time seconds to simulate progression over 10-15 seconds
    // Since React Query polls, we'll just track how many times it was polled.
    const pollCount = Number(localStorage.getItem(`pollCount_${caseId}`) || 0);
    localStorage.setItem(`pollCount_${caseId}`, String(pollCount + 1));

    if (pollCount < 2) {
      return { status: 'PENDING', progress: 15 };
    } else if (pollCount < 5) {
      return { status: 'ANALYZING', progress: 45 + (pollCount * 10) };
    } else {
      return { status: 'COMPLETED', progress: 100 };
    }
  },

  // 3. Fetch Full Investigation Data
  getCaseData: async (_caseId: string): Promise<typeof mockInvestigationData> => {
    await delay(1000);
    return mockInvestigationData;
  }
};
