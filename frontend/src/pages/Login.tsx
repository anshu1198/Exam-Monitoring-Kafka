import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import { GraduationCap, ShieldCheck, AlertCircle, UserCheck } from 'lucide-react';

export const Login: React.FC = () => {
  const [email, setEmail] = useState('teacher@school.edu');
  const [password, setPassword] = useState('Teacher@123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const res = await api.login({ email, password });
      const userData = {
        id: res.data.user_id,
        email: res.data.email,
        full_name: res.data.full_name,
        role: res.data.role,
        student_id: res.data.student_id,
        roll_number: res.data.roll_number,
        class_name: res.data.class_name,
        section: res.data.section,
        is_active: true,
        created_at: new Date().toISOString()
      };
      
      login(res.data.access_token, userData);

      if (userData.role === 'student') {
        navigate('/student-portal');
      } else {
        navigate('/');
      }
    } catch (err: any) {
      if (err.response?.data?.detail) {
        setError(err.response.data.detail);
      } else if (err.message && err.message !== 'Network Error') {
        setError(err.message);
      } else {
        setError('Unable to reach backend server. Please verify port 8000 is running or refresh the page.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 flex flex-col justify-center py-12 sm:px-6 lg:px-8">
      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center">
        <div className="w-14 h-14 rounded-2xl bg-blue-600 mx-auto flex items-center justify-center text-white shadow-xl shadow-blue-500/20">
          <GraduationCap className="w-8 h-8" />
        </div>
        <h2 className="mt-4 text-2xl font-bold tracking-tight text-white">
          ClassVision AI Monitor
        </h2>
        <p className="mt-1 text-xs text-slate-400">
          Assistive Classroom Activity & Behavior Observation System
        </p>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-slate-800/90 py-8 px-6 shadow-2xl rounded-2xl sm:px-10 border border-slate-700/80">
          <form className="space-y-5" onSubmit={handleSubmit}>
            {error && (
              <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-lg flex items-center gap-2 text-xs text-red-400">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <div>
              <label className="block text-xs font-medium text-slate-300">Email Address</label>
              <input
                type="email"
                required
                placeholder="teacher@school.edu or student@school.edu"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="mt-1.5 block w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-xs text-white placeholder-slate-500 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300">Password</label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="mt-1.5 block w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-xs text-white placeholder-slate-500 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full flex justify-center py-2.5 px-4 rounded-lg text-xs font-semibold text-white bg-blue-600 hover:bg-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500 shadow-md transition disabled:opacity-50"
            >
              {loading ? 'Authenticating...' : 'Sign In'}
            </button>
          </form>

          {/* Quick Demo Credentials */}
          <div className="mt-4 p-3 bg-slate-900/60 rounded-lg border border-slate-700 text-[11px] text-slate-400 space-y-2">
            <p className="font-semibold text-slate-300">Quick Demo Accounts (Click to Fill):</p>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => {
                  setEmail('teacher@school.edu');
                  setPassword('Teacher@123');
                  setError('');
                }}
                className="p-2 text-left rounded bg-slate-800 hover:bg-slate-700 border border-slate-600 transition"
              >
                <div className="font-bold text-blue-400">Teacher Login</div>
                <div className="text-[10px] text-slate-300 truncate">teacher@school.edu</div>
                <div className="text-[9px] text-slate-400">Pass: Teacher@123</div>
              </button>
              <button
                type="button"
                onClick={() => {
                  setEmail('student@school.edu');
                  setPassword('student123');
                  setError('');
                }}
                className="p-2 text-left rounded bg-slate-800 hover:bg-slate-700 border border-slate-600 transition"
              >
                <div className="font-bold text-emerald-400">Student Login</div>
                <div className="text-[10px] text-slate-300 truncate">student@school.edu</div>
                <div className="text-[9px] text-slate-400">Pass: student123</div>
              </button>
            </div>
          </div>

          <div className="mt-5 text-center text-xs text-slate-400">
            <span>Don't have an account? </span>
            <Link to="/register" className="text-blue-400 hover:text-blue-300 font-semibold underline">
              Register here
            </Link>
          </div>

          <div className="mt-6 pt-5 border-t border-slate-700/60 text-[11px] text-slate-400">
            <div className="flex items-center gap-2 text-emerald-400 font-medium mb-1">
              <ShieldCheck className="w-4 h-4" />
              <span>Ethical AI & Biometric Protection</span>
            </div>
            <p className="leading-relaxed">
              Teacher & Student role-segregated portals with informed student consent and secure deletion controls.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
