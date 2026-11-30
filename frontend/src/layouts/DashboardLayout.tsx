import React from 'react';
import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  LayoutDashboard,
  Video,
  UploadCloud,
  Users,
  GraduationCap,
  BarChart3,
  Settings,
  LogOut,
  ShieldAlert,
  ChevronRight,
  School,
  UserCheck,
  Zap,
  Scale,
  Award
} from 'lucide-react';

export const DashboardLayout: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const isStudent = user?.role === 'student';

  const teacherNavItems = [
    { label: 'Exam Dashboard', path: '/', icon: LayoutDashboard },
    { label: 'Live Exam Monitoring', path: '/live', icon: Video },
    { label: 'Kafka Telemetry', path: '/kafka', icon: Zap },
    { label: 'Pipeline Benchmarks', path: '/benchmarks', icon: Award },
    { label: 'Bias & Fairness Audit', path: '/fairness', icon: Scale },
    { label: 'Recorded Video Analysis', path: '/recorded', icon: UploadCloud },
    { label: 'Student Management', path: '/students', icon: Users },
    { label: 'Classrooms / Halls', path: '/classrooms', icon: School },
    { label: 'Analytics & Reports', path: '/analytics', icon: BarChart3 },
    { label: 'System Settings', path: '/settings', icon: Settings },
  ];

  const studentNavItems = [
    { label: 'My Activity & Report', path: '/student-portal', icon: UserCheck },
  ];

  const navItems = isStudent ? studentNavItems : teacherNavItems;

  return (
    <div className="flex h-screen bg-slate-100 overflow-hidden">
      {/* Sidebar */}
      <aside className="w-64 bg-slate-900 text-slate-300 flex flex-col border-r border-slate-800">
        <div className="h-16 flex items-center px-5 border-b border-slate-800 bg-slate-950/60">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-blue-600 flex items-center justify-center text-white shadow-md">
              <GraduationCap className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-sm font-semibold text-white tracking-tight leading-none">ExamVision AI</h1>
              <p className="text-[10px] text-indigo-400 font-medium mt-1">
                {isStudent ? 'Student Exam Portal' : 'Kafka Benchmarking Study'}
              </p>
            </div>
          </div>
        </div>

        {/* Navigation list */}
        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-xs font-medium transition-all ${
                    isActive
                      ? 'bg-blue-600 text-white font-semibold shadow-sm'
                      : 'text-slate-400 hover:text-white hover:bg-slate-800/60'
                  }`
                }
              >
                <Icon className="w-4 h-4" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        {/* Responsible AI Advisory Widget in Sidebar */}
        <div className="p-3 mx-3 mb-3 rounded-lg bg-slate-800/60 border border-slate-700/60 text-xs">
          <div className="flex items-center gap-1.5 text-amber-400 font-semibold mb-1">
            <ShieldAlert className="w-3.5 h-3.5" />
            <span>Assistive Observation</span>
          </div>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            {isStudent
              ? 'AI feedback helps you maintain classroom engagement and focus. Private to your profile.'
              : 'AI observations do not evaluate mental states or assign discipline. Final decisions rest with the teacher.'}
          </p>
        </div>

        {/* User Footer */}
        <div className="p-3 border-t border-slate-800 flex items-center justify-between bg-slate-950/40">
          <div className="flex items-center gap-2.5 overflow-hidden">
            <div className="w-8 h-8 rounded-full bg-blue-900 border border-blue-700 text-blue-200 flex items-center justify-center font-bold text-xs uppercase">
              {user?.full_name ? user.full_name[0] : (isStudent ? 'S' : 'T')}
            </div>
            <div className="overflow-hidden">
              <p className="text-xs font-medium text-white truncate">{user?.full_name || (isStudent ? 'Student' : 'Teacher')}</p>
              <p className="text-[10px] text-slate-400 capitalize">{user?.role || 'User'}</p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            title="Sign out"
            className="p-1.5 text-slate-400 hover:text-red-400 hover:bg-slate-800 rounded transition"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top bar */}
        <header className="h-14 bg-white border-b border-slate-200 flex items-center justify-between px-6 z-10">
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <span>Classroom Vision AI</span>
            <ChevronRight className="w-3.5 h-3.5 text-slate-400" />
            <span className="font-semibold text-slate-800">
              {isStudent ? 'Student Activity Console' : 'Teacher Observation Console'}
            </span>
          </div>
          <div className="flex items-center gap-4">
            <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full text-[11px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
              Computer Vision Pipeline Active
            </div>
          </div>
        </header>

        {/* Page View Body */}
        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
