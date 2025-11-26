import { Navigate, Route, Routes } from "react-router-dom";
import { AppProvider } from "./context/AppContext";
import { DashboardLayout } from "./layouts/DashboardLayout";
import { OverviewPage } from "./pages/OverviewPage";
import { ScrapePage } from "./pages/ScrapePage";
import { StudentsPage } from "./pages/StudentsPage";
import { ResultsPage } from "./pages/ResultsPage";
import { SubjectsPage } from "./pages/SubjectsPage";
import { NotFound } from "./pages/NotFound";

export default function App() {
  return (
    <AppProvider>
      <Routes>
        <Route element={<DashboardLayout />}>
          <Route index element={<OverviewPage />} />
          <Route path="scrape" element={<ScrapePage />} />
          <Route path="students" element={<StudentsPage />} />
          <Route path="results" element={<ResultsPage />} />
          <Route path="subjects" element={<SubjectsPage />} />
          <Route path="home" element={<Navigate to="/" replace />} />
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </AppProvider>
  );
}
