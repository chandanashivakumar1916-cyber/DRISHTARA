import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import { AppLayout } from './components/AppLayout';
import { HomePage } from './pages/HomePage';
import { LoginPage, RegisterPage } from './pages/AuthPages';
import { DashboardPage } from './pages/DashboardPage';
import { MessageCheckerPage } from './pages/MessageCheckerPage';
import { LinkCheckerPage } from './pages/LinkCheckerPage';
import { VerifyBeforePayPage } from './pages/VerifyBeforePayPage';
import { IncidentsPage } from './pages/IncidentsPage';
import { IncidentDetailPage } from './pages/IncidentDetailPage';
import { EvidencePage } from './pages/EvidencePage';
import { TimelinePage } from './pages/TimelinePage';
import { ResponseGuidePage } from './pages/ResponseGuidePage';
import { ReportingCentrePage } from './pages/ReportingCentrePage';
import { SettingsPage } from './pages/SettingsPage';
import { PrivacyPolicyPage, TermsPage } from './pages/LegalPages';

export function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <AppLayout>
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/message-checker" element={<MessageCheckerPage />} />
            <Route path="/link-checker" element={<LinkCheckerPage />} />
            <Route path="/verify-before-you-pay" element={<VerifyBeforePayPage />} />
            <Route path="/incidents" element={<IncidentsPage />} />
            <Route path="/incidents/:id" element={<IncidentDetailPage />} />
            <Route path="/evidence" element={<EvidencePage />} />
            <Route path="/timeline" element={<TimelinePage />} />
            <Route path="/response-guide" element={<ResponseGuidePage />} />
            <Route path="/reporting-centre" element={<ReportingCentrePage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/privacy" element={<PrivacyPolicyPage />} />
            <Route path="/terms" element={<TermsPage />} />
          </Routes>
        </AppLayout>
      </BrowserRouter>
    </AppProvider>
  );
}

export default App;
