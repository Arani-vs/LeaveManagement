import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import RoleSelection from './pages/auth/RoleSelection';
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
        <Route path="/" element={<RoleSelection />} />
        <Route path="/login" element={<Login />} />
        <Route path="/login/employee" element={<Navigate to="/login" replace />} />
        <Route path="/login/manager" element={<Navigate to="/login" replace />} />
        <Route path="/login/admin" element={<Navigate to="/login" replace />} />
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
