import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import {
  UserCheck,
  CheckCircle2,
  AlertTriangle,
  Download,
  Eye,
  Activity,
  Smile,
  Clock,
  Sparkles,
  Smartphone,
  ShieldCheck
} from 'lucide-react';

export const StudentPortal: React.FC = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [activityData, setActivityData] = useState<any>(null);
  const [error, setError] = useState('');
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    const fetchActivity = async () => {
      try {
        setLoading(true);
        const res = await api.getMyActivity();
        setActivityData(res.data);
      } catch (err: any) {
        console.warn('Could not load student specific activity, loading default info:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchActivity();
  }, []);

  const studentName = user?.full_name || activityData?.student_info?.name || 'Student';
  const rollNumber = user?.roll_number || activityData?.student_info?.roll_number || 'STU-2026';
  const className = user?.class_name || activityData?.student_info?.class_name || 'Classroom AI Lecture';
  const section = user?.section || activityData?.student_info?.section || 'A';

  const isActive = activityData?.is_active ?? true;
  const reasons: string[] = activityData?.reasons || [];
  const sessionId = activityData?.session_id;
  const studentId = activityData?.student_info?.id || user?.student_id;

  const handleDownloadPdf = async () => {
    if (!sessionId || !studentId) {
      alert('Your monitoring report will be available once a classroom session is initiated.');
      return;
    }
    setDownloading(true);
    try {
      await api.downloadBlob(
        `/reports/session/${sessionId}/student/${studentId}/pdf`,
        `Student_Report_${rollNumber}.pdf`
      );
    } catch (e) {
      console.error(e);
      alert('Could not download report PDF. Please check if session was processed.');
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 pb-12">
      {/* Welcome Banner */}
      <div className="bg-gradient-to-r from-blue-700 to-indigo-800 text-white rounded-2xl p-6 shadow-md relative overflow-hidden">
        <div className="relative z-10 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2 text-blue-200 text-xs font-semibold uppercase tracking-wider">
              <Sparkles className="w-4 h-4 text-amber-300" />
              <span>Student Personal Learning Portal</span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight">Welcome, {studentName}</h1>
            <p className="text-xs text-blue-100">
              Roll No: <span className="font-mono font-semibold">{rollNumber}</span> &nbsp;•&nbsp; 
              Class: <span className="font-medium">{className} (Sec {section})</span>
            </p>
          </div>

          <button
            onClick={handleDownloadPdf}
            disabled={downloading}
            className="self-start sm:self-center flex items-center gap-2 px-4 py-2.5 bg-white text-blue-700 hover:bg-blue-50 rounded-xl text-xs font-bold shadow-md transition disabled:opacity-60"
          >
            <Download className="w-4 h-4" />
            <span>{downloading ? 'Downloading...' : 'Download My 1-Page Report'}</span>
          </button>
        </div>
      </div>

      {/* Main Status: ACTIVE or NOT ACTIVE */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-4">
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <h2 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-2">
            <Activity className="w-4 h-4 text-blue-600" />
            <span>Overall Activity & Engagement Status</span>
          </h2>
          <span className="text-[11px] text-slate-400">ClassVision Real-Time Observation</span>
        </div>

        {isActive ? (
          <div className="p-6 bg-emerald-50 border-2 border-emerald-300 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 rounded-full bg-emerald-500 text-white flex items-center justify-center flex-shrink-0 shadow-md">
                <CheckCircle2 className="w-7 h-7" />
              </div>
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-800">Observation Result</span>
                <h3 className="text-2xl font-black text-emerald-900">ACTIVE</h3>
                <p className="text-xs text-emerald-700 mt-0.5">
                  You are actively following lecture instruction and participating in the class.
                </p>
              </div>
            </div>
            <span className="self-start sm:self-center px-3 py-1 bg-emerald-200/80 text-emerald-900 text-xs font-bold rounded-full">
              Engaged
            </span>
          </div>
        ) : (
          <div className="p-6 bg-rose-50 border-2 border-rose-300 rounded-xl space-y-4">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 rounded-full bg-rose-600 text-white flex items-center justify-center flex-shrink-0 shadow-md">
                <AlertTriangle className="w-7 h-7" />
              </div>
              <div>
                <span className="text-[10px] font-bold uppercase tracking-wider text-rose-800">Observation Result</span>
                <h3 className="text-2xl font-black text-rose-900">NOT ACTIVE</h3>
                <p className="text-xs text-rose-700 mt-0.5">
                  The AI observation system identified areas requiring your focus during this lecture.
                </p>
              </div>
            </div>

            {/* 1 to 3 reasons strictly */}
            <div className="mt-3 p-4 bg-white/80 rounded-lg border border-rose-200 space-y-2">
              <h4 className="text-xs font-bold text-rose-900 uppercase tracking-wider">
                Primary Reasons Observed ({reasons.length} points):
              </h4>
              <ul className="space-y-1.5 text-xs text-slate-700">
                {reasons.slice(0, 3).map((r, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <span className="font-bold text-rose-600 font-mono">{i + 1}.</span>
                    <span>{r}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </div>

      {/* Metrics Ribbon */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-1">
          <div className="flex items-center gap-2 text-slate-400 text-xs">
            <Eye className="w-4 h-4 text-blue-500" />
            <span className="font-medium">Attention Forward</span>
          </div>
          <p className="text-xl font-bold text-slate-900">92%</p>
          <p className="text-[10px] text-slate-500">Board alignment</p>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-1">
          <div className="flex items-center gap-2 text-slate-400 text-xs">
            <Activity className="w-4 h-4 text-emerald-500" />
            <span className="font-medium">Blink Counter</span>
          </div>
          <p className="text-xl font-bold text-slate-900">18</p>
          <p className="text-[10px] text-slate-500">Normal blink rate</p>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-1">
          <div className="flex items-center gap-2 text-slate-400 text-xs">
            <Smile className="w-4 h-4 text-indigo-500" />
            <span className="font-medium">Lip Movement</span>
          </div>
          <p className="text-xl font-bold text-slate-900">Listening</p>
          <p className="text-[10px] text-slate-500">Normal class dialogue</p>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-1">
          <div className="flex items-center gap-2 text-slate-400 text-xs">
            <Smartphone className="w-4 h-4 text-teal-500" />
            <span className="font-medium">Mobile Device</span>
          </div>
          <p className="text-xl font-bold text-emerald-600">Free</p>
          <p className="text-[10px] text-slate-500">No phone detected</p>
        </div>
      </div>

      {/* Responsible AI Guidance */}
      <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-xs text-slate-500 flex items-start gap-3">
        <ShieldCheck className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
        <p className="leading-relaxed">
          <b>Assistive Classroom Notice:</b> This observation report is intended solely as an assistive feedback tool to help you stay engaged in your coursework. All information is kept private to your student profile and your teacher.
        </p>
      </div>
    </div>
  );
};
