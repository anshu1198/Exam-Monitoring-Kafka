import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { DashboardLayout } from './layouts/DashboardLayout';
import { Login } from './pages/Login';
import { Register } from './pages/Register';
import { Dashboard } from './pages/Dashboard';
import { LiveMonitoring } from './pages/LiveMonitoring';
import { RecordedAnalysis } from './pages/RecordedAnalysis';
import { StudentManagement } from './pages/StudentManagement';
import { Classrooms } from './pages/Classrooms';
import { ClassAnalytics } from './pages/ClassAnalytics';
import { StudentReport } from './pages/StudentReport';
import { Settings } from './pages/Settings';
import { StudentPortal } from './pages/StudentPortal';
import { KafkaDashboard } from './pages/KafkaDashboard';
import { BenchmarkDashboard } from './pages/BenchmarkDashboard';
import { FairnessAudit } from './pages/FairnessAudit';

const ProtectedRoute: React.FC<{ children: React.ReactNode; teacherOnly?: boolean }> = ({ children, teacherOnly = false }) => {
  const { user, token, loading } = useAuth();
  if (loading) {
    return <div className="min-h-screen flex items-center justify-center text-xs text-slate-500">Authenticating...</div>;
  }
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  if (teacherOnly && user?.role === 'student') {
    return <Navigate to="/student-portal" replace />;
  }
  return <>{children}</>;
};

const RootRedirect: React.FC = () => {
  const { user } = useAuth();
  if (user?.role === 'student') {
    return <Navigate to="/student-portal" replace />;
  }
  return <Dashboard />;
};

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <DashboardLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<RootRedirect />} />
            <Route path="student-portal" element={<StudentPortal />} />
            
            {/* Teacher Protected Routes */}
            <Route path="live" element={<ProtectedRoute teacherOnly><LiveMonitoring /></ProtectedRoute>} />
            <Route path="kafka" element={<ProtectedRoute teacherOnly><KafkaDashboard /></ProtectedRoute>} />
            <Route path="benchmarks" element={<ProtectedRoute teacherOnly><BenchmarkDashboard /></ProtectedRoute>} />
            <Route path="fairness" element={<ProtectedRoute teacherOnly><FairnessAudit /></ProtectedRoute>} />
            <Route path="recorded" element={<ProtectedRoute teacherOnly><RecordedAnalysis /></ProtectedRoute>} />
            <Route path="students" element={<ProtectedRoute teacherOnly><StudentManagement /></ProtectedRoute>} />
            <Route path="classrooms" element={<ProtectedRoute teacherOnly><Classrooms /></ProtectedRoute>} />
            <Route path="analytics" element={<ProtectedRoute teacherOnly><ClassAnalytics /></ProtectedRoute>} />
            <Route path="student-report" element={<ProtectedRoute teacherOnly><StudentReport /></ProtectedRoute>} />
            <Route path="settings" element={<ProtectedRoute teacherOnly><Settings /></ProtectedRoute>} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
};

export default App;
