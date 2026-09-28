import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { CaseIntake } from './components/CaseIntake';
import { InvestigationWrapper } from './components/InvestigationWrapper';

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<CaseIntake />} />
      <Route path="/dashboard/:caseId" element={<InvestigationWrapper />} />
      {/* Redirect old /dashboard route if they hit it directly without a caseId */}
      <Route path="/dashboard" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  );
}

export default App;
