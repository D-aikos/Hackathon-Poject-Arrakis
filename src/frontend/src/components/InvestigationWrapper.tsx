import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../api';
import { InvestigationProgress } from './InvestigationProgress';
import { InvestigationDashboard } from './InvestigationDashboard';

export function InvestigationWrapper() {
  const { caseId } = useParams<{ caseId: string }>();
  const navigate = useNavigate();

  // 1. Poll the status API
  const { data: statusData } = useQuery({
    queryKey: ['caseStatus', caseId],
    queryFn: () => api.getCaseStatus(caseId!),
    refetchInterval: (query) => {
      // If completed, stop polling (return false). Otherwise poll every 1.5s
      return query.state.data?.status === 'COMPLETED' ? false : 1500;
    },
    enabled: !!caseId, // Only run if caseId exists
  });

  // 2. Fetch full data once status is COMPLETED
  const { data: investigationData } = useQuery({
    queryKey: ['caseData', caseId],
    queryFn: () => api.getCaseData(caseId!),
    enabled: statusData?.status === 'COMPLETED',
  });

  // If status is undefined or pending/analyzing, show the progress screen
  if (!statusData || statusData.status !== 'COMPLETED') {
    return (
      <InvestigationProgress 
        progress={statusData?.progress || 0} 
        status={statusData?.status || 'INITIALIZING'} 
      />
    );
  }

  // If status is completed but data is still fetching, you could show a brief loading spinner
  // but usually it's almost instant.
  if (!investigationData) {
    return (
      <div className="min-h-screen bg-[#0e0e0e] flex items-center justify-center text-white">
        Loading Graph Data...
      </div>
    );
  }

  return (
    <InvestigationDashboard 
      data={investigationData} 
      onBack={() => navigate('/')} 
    />
  );
}
