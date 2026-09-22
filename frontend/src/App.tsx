import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import AdminLayout from "./components/layout/AdminLayout";
import LandingPage from "./pages/LandingPage";
import FindVehiclePage from "./pages/FindVehiclePage";
import DashboardPage from "./pages/admin/DashboardPage";
import ZonesPage from "./pages/admin/ZonesPage";
import CamerasPage from "./pages/admin/CamerasPage";
import SessionsPage from "./pages/admin/SessionsPage";
import MonitorPage from "./pages/admin/MonitorPage";
import MapPage from "./pages/admin/MapPage";

/**
 * vFinder — Root Application
 *
 * Routes:
 *   /            Landing page
 *   /find        Vehicle owner search
 *   /admin       Admin dashboard (nested)
 *   /admin/sessions
 *   /admin/zones
 *   /admin/cameras
 *   /admin/monitor
 *   /admin/map
 */
function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/find" element={<FindVehiclePage />} />

        {/* Admin shell with sidebar */}
        <Route path="/admin" element={<AdminLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="sessions" element={<SessionsPage />} />
          <Route path="zones" element={<ZonesPage />} />
          <Route path="cameras" element={<CamerasPage />} />
          <Route path="monitor" element={<MonitorPage />} />
          <Route path="map" element={<MapPage />} />
        </Route>

        {/* Fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
