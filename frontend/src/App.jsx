import { BrowserRouter, Routes, Route } from 'react-router-dom';
import LandingPage from './pages/landingpage/LandingPage';
import Login from './pages/auth/Login';
import EmployeeDashboard from './pages/dashboard/EmployeeDashboard';
import ManagerDashboard from './pages/dashboard/ManagerDashboard';
import AdminDashboard from './pages/dashboard/AdminDashboard';
import ApplyLeave from './pages/leave/ApplyLeave';
import LeaveHistory from './pages/leave/LeaveHistory';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<Login />} />
        <Route path="/employee/dashboard" element={<EmployeeDashboard />} />
        <Route path="/manager/dashboard" element={<ManagerDashboard />} />
        <Route path="/admin/dashboard" element={<AdminDashboard />} />
        <Route path="/leave/apply" element={<ApplyLeave />} />
        <Route path="/leave/history" element={<LeaveHistory />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
