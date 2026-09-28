import { useState } from 'react';
import { CaseIntake } from './components/CaseIntake';
import { InvestigationDashboard } from './components/InvestigationDashboard';

function App() {
  const [screen, setScreen] = useState<'intake' | 'dashboard'>('intake');

  return (
    <>
      {screen === 'intake' && (
        <CaseIntake onInvestigate={() => setScreen('dashboard')} />
      )}
      {screen === 'dashboard' && (
        <InvestigationDashboard onBack={() => setScreen('intake')} />
      )}
    </>
  );
}

export default App;
