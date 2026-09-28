import { BrowserRouter, Routes, Route, useNavigate } from 'react-router-dom';
import { CaseIntake } from './components/CaseIntake';
import { InvestigationDashboard } from './components/InvestigationDashboard';

function AppRoutes() {
  const navigate = useNavigate();

  return (
    <Routes>
      <Route path="/" element={<CaseIntake onInvestigate={() => navigate('/dashboard')} />} />
      <Route path="/dashboard" element={<InvestigationDashboard onBack={() => navigate('/')} />} />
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
