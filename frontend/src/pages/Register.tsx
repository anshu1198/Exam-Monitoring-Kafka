import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import { GraduationCap, UserCheck, ShieldCheck, AlertCircle, CheckCircle2 } from 'lucide-react';

export const Register: React.FC = () => {
  const [role, setRole] = useState<'teacher' | 'student'>('student');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  
  // Student-specific fields
  const [rollNumber, setRollNumber] = useState('');
  const [className, setClassName] = useState('B.Tech CS 3rd Year');
  const [section, setSection] = useState('A');

  // Teacher-specific fields
  const [department, setDepartment] = useState('Computer Science');

  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);
  
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    if (password !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }
    if (password.length < 6) {
      setError('Password must be at least 6 characters');
      return;
    }

    if (role === 'student' && !rollNumber.trim()) {
      setError('Please provide a valid Roll Number');
      return;
    }

    setLoading(true);

    try {
      const payload: any = {
        email,
        password,
        full_name: fullName,
        role: role
      };

      if (role === 'student') {
        payload.roll_number = rollNumber.trim();
        payload.class_name = className;
        payload.section = section;
      } else {
        payload.department = department;
      }

      await api.register(payload);
      setSuccess('Account created successfully! Logging you in...');

      // Auto login
      const loginRes = await api.login({ email, password });
      login(loginRes.data.access_token, {
        id: loginRes.data.user_id,
        email: loginRes.data.email,
        full_name: loginRes.data.full_name,
        role: loginRes.data.role,
        student_id: loginRes.data.student_id,
        roll_number: loginRes.data.roll_number,
        class_name: loginRes.data.class_name,
        section: loginRes.data.section,
        is_active: true,
        created_at: new Date().toISOString()
      });

      setTimeout(() => {
        if (role === 'student') {
          navigate('/student-portal');
        } else {
          navigate('/');
        }
      }, 700);

    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create account. Please check your details.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 flex flex-col justify-center py-10 sm:px-6 lg:px-8">
      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center">
        <div className="w-14 h-14 rounded-2xl bg-blue-600 mx-auto flex items-center justify-center text-white shadow-xl shadow-blue-500/20">
          <GraduationCap className="w-8 h-8" />
        </div>
        <h2 className="mt-4 text-2xl font-bold tracking-tight text-white">
          Create Account
        </h2>
        <p className="mt-1 text-xs text-slate-400">
          Register to access ClassVision AI Classroom Monitoring Portal
        </p>
      </div>

      <div className="mt-6 sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-slate-800/90 py-7 px-6 shadow-2xl rounded-2xl sm:px-10 border border-slate-700/80">
          {/* Role Selection Tabs */}
          <div className="flex bg-slate-900 p-1 rounded-xl mb-5 border border-slate-700">
            <button
              type="button"
              onClick={() => setRole('student')}
              className={`flex-1 py-2 text-xs font-semibold rounded-lg transition flex items-center justify-center gap-1.5 ${
                role === 'student'
                  ? 'bg-blue-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <UserCheck className="w-4 h-4" />
              <span>Student Account</span>
            </button>
            <button
              type="button"
              onClick={() => setRole('teacher')}
              className={`flex-1 py-2 text-xs font-semibold rounded-lg transition flex items-center justify-center gap-1.5 ${
                role === 'teacher'
                  ? 'bg-blue-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <GraduationCap className="w-4 h-4" />
              <span>Teacher Account</span>
            </button>
          </div>

          <form className="space-y-4" onSubmit={handleSubmit}>
            {error && (
              <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-lg flex items-center gap-2 text-xs text-red-400">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span>{error}</span>
              </div>
            )}

            {success && (
              <div className="p-3 bg-emerald-500/10 border border-emerald-500/20 rounded-lg flex items-center gap-2 text-xs text-emerald-400">
                <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
                <span>{success}</span>
              </div>
            )}

            <div>
              <label className="block text-xs font-medium text-slate-300">Full Name</label>
              <input
                type="text"
                required
                placeholder="e.g. John Doe"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="mt-1 block w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white placeholder-slate-500 focus:border-blue-500 outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300">Email Address</label>
              <input
                type="email"
                required
                placeholder={role === 'student' ? 'student@school.edu' : 'teacher@school.edu'}
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="mt-1 block w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white placeholder-slate-500 focus:border-blue-500 outline-none"
              />
            </div>

            {role === 'student' ? (
              <>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-medium text-slate-300">Roll Number</label>
                    <input
                      type="text"
                      required
                      placeholder="e.g. CS2026-045"
                      value={rollNumber}
                      onChange={(e) => setRollNumber(e.target.value)}
                      className="mt-1 block w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white placeholder-slate-500 focus:border-blue-500 outline-none font-mono"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-slate-300">Section</label>
                    <input
                      type="text"
                      required
                      placeholder="e.g. A, B, C"
                      value={section}
                      onChange={(e) => setSection(e.target.value)}
                      className="mt-1 block w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white placeholder-slate-500 focus:border-blue-500 outline-none uppercase"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-medium text-slate-300">Class / Program</label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. B.Tech Computer Science 3rd Year"
                    value={className}
                    onChange={(e) => setClassName(e.target.value)}
                    className="mt-1 block w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white placeholder-slate-500 focus:border-blue-500 outline-none"
                  />
                </div>
              </>
            ) : (
              <div>
                <label className="block text-xs font-medium text-slate-300">Department</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Computer Science & Engineering"
                  value={department}
                  onChange={(e) => setDepartment(e.target.value)}
                  className="mt-1 block w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white placeholder-slate-500 focus:border-blue-500 outline-none"
                />
              </div>
            )}

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-300">Password</label>
                <input
                  type="password"
                  required
                  placeholder="At least 6 chars"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="mt-1 block w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white placeholder-slate-500 focus:border-blue-500 outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-300">Confirm Password</label>
                <input
                  type="password"
                  required
                  placeholder="Re-enter password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  className="mt-1 block w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-xs text-white placeholder-slate-500 focus:border-blue-500 outline-none"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full mt-2 flex justify-center py-2.5 px-4 rounded-lg text-xs font-semibold text-white bg-blue-600 hover:bg-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500 shadow-md transition disabled:opacity-50"
            >
              {loading ? 'Creating Account...' : `Register as ${role === 'student' ? 'Student' : 'Teacher'}`}
            </button>
          </form>

          <div className="mt-5 pt-4 border-t border-slate-700/60 text-center text-xs text-slate-400">
            <span>Already have an account? </span>
            <Link to="/login" className="text-blue-400 hover:text-blue-300 font-semibold underline">
              Sign In here
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};
