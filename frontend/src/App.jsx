import { Navigate, Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar.jsx";
import Sidebar from "./components/Sidebar.jsx";
import LandingPage from "./pages/LandingPage.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import IdeaSubmission from "./pages/IdeaSubmission.jsx";
import ValidationReport from "./pages/ValidationReport.jsx";
import MarketResearch from "./pages/MarketResearch.jsx";
import Competitors from "./pages/Competitors.jsx";
import FinancialForecast from "./pages/FinancialForecast.jsx";
import StartupRoadmap from "./pages/StartupRoadmap.jsx";
import SavedReports from "./pages/SavedReports.jsx";
import Feedback from "./pages/Feedback.jsx";
import Settings from "./pages/Settings.jsx";

function Shell({ children }) {
  return (
    <>
      <Navbar />
      <div className="shell">
        <Sidebar />
        <main className="main">{children}</main>
      </div>
    </>
  );
}

export default function App() {
  const wrap = (el) => <Shell>{el}</Shell>;
  return (
    <Routes>
      <Route path="/" element={<><Navbar /><LandingPage /></>} />
      <Route path="/dashboard" element={wrap(<Dashboard />)} />
      <Route path="/new" element={wrap(<IdeaSubmission />)} />
      <Route path="/saved" element={wrap(<SavedReports />)} />
      <Route path="/reports/:id" element={wrap(<ValidationReport />)} />
      <Route path="/reports/:id/market" element={wrap(<MarketResearch />)} />
      <Route path="/reports/:id/competitors" element={wrap(<Competitors />)} />
      <Route path="/reports/:id/forecast" element={wrap(<FinancialForecast />)} />
      <Route path="/reports/:id/roadmap" element={wrap(<StartupRoadmap />)} />
      <Route path="/feedback" element={wrap(<Feedback />)} />
      <Route path="/settings" element={wrap(<Settings />)} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
