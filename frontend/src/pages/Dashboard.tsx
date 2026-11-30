import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import { MonitoringSession, Classroom } from '../types';
import {
  Video,
  UploadCloud,
  Users,
  School,
  Play,
  Clock,
  ArrowRight,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  Zap
} from 'lucide-react';

export const Dashboard: React.FC = () => {
  const [sessions, setSessions] = useState<MonitoringSession[]>([]);
  const [classrooms, setClassrooms] = useState<Classroom[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const fetchData = async () => {
    try {
      const [sessRes, classRes] = await Promise.all([
        api.getSessions(),
        api.getClassrooms()
      ]);
      setSessions(sessRes.data);
      setClassrooms(classRes.data);
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleCompleteSession = async (sessionId: number) => {
    try {
      await api.completeSession(sessionId);
      fetchData();
    } catch (err) {
      console.error('Failed to complete session:', err);
    }
  };

  const handleDeleteSession = async (sessionId: number) => {
    if (!window.confirm("Are you sure you want to delete this session?")) return;
    try {
      await api.deleteSession(sessionId);
      fetchData();
    } catch (err) {
      console.error('Failed to delete session:', err);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner / Welcome */}
      <div className="bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 rounded-2xl p-6 text-white shadow-md relative overflow-hidden border border-slate-800">
        <div className="relative z-10 max-w-3xl">
          <div className="flex items-center gap-2 mb-2">
            <span className="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-indigo-500/30 text-indigo-200 border border-indigo-400/30">
              Exam Proctoring & Streaming Architecture
            </span>
            <span className="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-400/30">
              Kafka KRaft Streaming Active
            </span>
          </div>
          <h1 className="text-xl font-bold">Real-Time Exam Monitoring: A Kafka Benchmark Study</h1>
          <p className="text-xs text-indigo-100 mt-2 leading-relaxed">
            Multi-student examination monitoring with Apache Kafka event streaming, on-device edge computer vision,
            reproducible pipeline benchmarking (Pipeline A vs B vs C), and ethical bias/fairness auditing.
          </p>
          <div className="flex flex-wrap gap-3 mt-4">
            <button
              onClick={() => navigate('/live')}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-xs shadow-md transition"
            >
              <Video className="w-4 h-4" />
              <span>Launch Live Exam Monitor</span>
            </button>
            <button
              onClick={() => navigate('/benchmarks')}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-white/10 hover:bg-white/20 text-white font-medium text-xs border border-white/20 transition"
            >
              <Play className="w-4 h-4 text-emerald-400" />
              <span>Pipeline Benchmarking Engine</span>
            </button>
            <button
              onClick={() => navigate('/kafka')}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-white/10 hover:bg-white/20 text-white font-medium text-xs border border-white/20 transition"
            >
              <Zap className="w-4 h-4 text-amber-400" />
              <span>Kafka Cluster Telemetry</span>
            </button>
          </div>
        </div>
      </div>

      {/* Quick Action Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div
          onClick={() => navigate('/live')}
          className="p-5 bg-white rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition cursor-pointer group"
        >
          <div className="w-10 h-10 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center mb-3 group-hover:scale-105 transition">
            <Video className="w-5 h-5" />
          </div>
          <h2 className="text-xs font-bold text-slate-800">Live Exam Monitoring</h2>
          <p className="text-[11px] text-slate-500 mt-1">Real-time candidate monitoring with observable visual cues</p>
        </div>

        <div
          onClick={() => navigate('/benchmarks')}
          className="p-5 bg-white rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition cursor-pointer group"
        >
          <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center mb-3 group-hover:scale-105 transition">
            <Play className="w-5 h-5 text-indigo-600" />
          </div>
          <h2 className="text-xs font-bold text-slate-800">Pipeline Benchmarks</h2>
          <p className="text-[11px] text-slate-500 mt-1">Direct vs Kafka vs On-Device comparative evaluation</p>
        </div>

        <div
          onClick={() => navigate('/kafka')}
          className="p-5 bg-white rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition cursor-pointer group"
        >
          <div className="w-10 h-10 rounded-lg bg-purple-50 text-purple-600 flex items-center justify-center mb-3 group-hover:scale-105 transition">
            <Zap className="w-5 h-5 text-purple-600" />
          </div>
          <h2 className="text-xs font-bold text-slate-800">Kafka Streaming Status</h2>
          <p className="text-[11px] text-slate-500 mt-1">Inspect topic partitioning, lag, and dead-letter queues</p>
        </div>

        <div
          onClick={() => navigate('/fairness')}
          className="p-5 bg-white rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition cursor-pointer group"
        >
          <div className="w-10 h-10 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center mb-3 group-hover:scale-105 transition">
            <ShieldCheck className="w-5 h-5 text-emerald-600" />
          </div>
          <h2 className="text-xs font-bold text-slate-800">Bias & Fairness Audit</h2>
          <p className="text-[11px] text-slate-500 mt-1">Robustness across lighting, angles, and facial occlusions</p>
        </div>
      </div>

      {/* Recent Monitoring Sessions Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
          <div>
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">Recent Monitoring Sessions</h3>
            <p className="text-[11px] text-slate-500">View real-time or completed classroom observation sessions</p>
          </div>
          <button
            onClick={() => navigate('/recorded')}
            className="text-xs font-semibold text-blue-600 hover:text-blue-700 flex items-center gap-1"
          >
            <span>New Session</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>

        {sessions.length === 0 ? (
          <div className="py-12 text-center">
            <Clock className="w-8 h-8 text-slate-300 mx-auto mb-2" />
            <p className="text-xs text-slate-500 font-medium">No monitoring sessions found</p>
            <p className="text-[11px] text-slate-400 mt-1">Create a live or recorded video monitoring session to begin</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-500 border-b border-slate-200 font-medium">
                <tr>
                  <th className="px-5 py-3">Session Name</th>
                  <th className="px-5 py-3">Type</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3">Frames Processed</th>
                  <th className="px-5 py-3">Created</th>
                  <th className="px-5 py-3 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {sessions.slice(0, 8).map((s) => (
                  <tr key={s.id} className="hover:bg-slate-50/60 transition">
                    <td className="px-5 py-3 font-semibold text-slate-900">{s.session_name}</td>
                    <td className="px-5 py-3 capitalize">
                      <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-[10px] font-medium bg-slate-100 text-slate-700">
                        {s.session_type === 'live' ? <Video className="w-3 h-3 text-emerald-600" /> : <UploadCloud className="w-3 h-3 text-indigo-600" />}
                        {s.session_type}
                      </span>
                    </td>
                    <td className="px-5 py-3">
                      <span
                        className={`inline-block px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                          s.status === 'completed'
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                            : s.status === 'in_progress'
                            ? 'bg-blue-50 text-blue-700 border border-blue-200 animate-pulse'
                            : 'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {s.status.replace('_', ' ').toUpperCase()}
                      </span>
                    </td>
                    <td className="px-5 py-3 font-mono text-[11px]">
                      {s.processed_frames} / {s.total_frames || '-'}
                    </td>
                    <td className="px-5 py-3 text-slate-500 text-[11px]">
                      {new Date(s.created_at).toLocaleString()}
                    </td>
                    <td className="px-5 py-3 text-right">
                      <div className="flex items-center justify-end gap-1.5">
                        {s.status === 'in_progress' && (
                          <button
                            onClick={() => handleCompleteSession(s.id)}
                            title="Mark session as completed"
                            className="px-2 py-1 rounded bg-amber-50 text-amber-800 hover:bg-amber-100 font-semibold text-[10px] border border-amber-200 transition"
                          >
                            Complete
                          </button>
                        )}
                        {s.session_type === 'live' ? (
                          <button
                            onClick={() => navigate(`/live?session=${s.id}`)}
                            className="px-2.5 py-1 rounded bg-blue-50 text-blue-700 hover:bg-blue-100 font-medium text-[11px] transition"
                          >
                            View Feed
                          </button>
                        ) : (
                          <button
                            onClick={() => navigate(`/analytics?session=${s.id}`)}
                            className="px-2.5 py-1 rounded bg-indigo-50 text-indigo-700 hover:bg-indigo-100 font-medium text-[11px] transition"
                          >
                            View Report
                          </button>
                        )}
                        <button
                          onClick={() => handleDeleteSession(s.id)}
                          title="Delete Session"
                          className="p-1 text-slate-400 hover:text-red-500 rounded transition"
                        >
                          <AlertTriangle className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

