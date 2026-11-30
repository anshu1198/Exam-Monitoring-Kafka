import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import { MonitoringSession, ClassDashboardData } from '../types';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  AreaChart,
  Area
} from 'recharts';
import {
  BarChart3,
  Download,
  Users,
  Smartphone,
  Moon,
  Eye,
  FileSpreadsheet,
  FileText,
  Filter,
  ArrowRight,
  ShieldAlert
} from 'lucide-react';

export const ClassAnalytics: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [sessions, setSessions] = useState<MonitoringSession[]>([]);
  const [selectedSessionId, setSelectedSessionId] = useState<number | null>(null);
  const [dashboardData, setDashboardData] = useState<ClassDashboardData | null>(null);
  const [sessionTracks, setSessionTracks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState<string | null>(null);

  const navigate = useNavigate();

  const handleDownload = async (type: 'pdf' | 'excel' | 'csv') => {
    if (!selectedSessionId) return;
    setDownloading(type);
    try {
      if (type === 'pdf') {
        await api.downloadBlob(`/reports/session/${selectedSessionId}/class/pdf`, `classroom_report_session_${selectedSessionId}.pdf`);
      } else if (type === 'excel') {
        await api.downloadBlob(`/reports/session/${selectedSessionId}/excel`, `session_${selectedSessionId}_report.xlsx`);
      } else if (type === 'csv') {
        await api.downloadBlob(`/reports/session/${selectedSessionId}/csv`, `session_${selectedSessionId}_events.csv`);
      }
    } catch (err: any) {
      console.error('Download failed, using direct url fallback:', err);
      const fallbackUrl = type === 'pdf'
        ? api.getClassPdfUrl(selectedSessionId)
        : type === 'excel'
        ? api.getSessionExcelUrl(selectedSessionId)
        : api.getSessionCsvUrl(selectedSessionId);
      window.open(fallbackUrl, '_blank');
    } finally {
      setDownloading(null);
    }
  };

  const handleStudentDownload = async (studentId: number, rollNumber: string, type: 'pdf' | 'excel' | 'csv') => {
    if (!selectedSessionId) return;
    const roll = rollNumber || studentId;
    try {
      if (type === 'pdf') {
        await api.downloadBlob(`/reports/session/${selectedSessionId}/student/${studentId}/pdf`, `student_report_${selectedSessionId}_${roll}.pdf`);
      } else if (type === 'excel') {
        await api.downloadBlob(`/reports/session/${selectedSessionId}/student/${studentId}/excel`, `student_report_${selectedSessionId}_${roll}.xlsx`);
      } else if (type === 'csv') {
        await api.downloadBlob(`/reports/session/${selectedSessionId}/student/${studentId}/csv`, `student_events_${selectedSessionId}_${roll}.csv`);
      }
    } catch (err) {
      console.error('Student download failed, using direct url fallback:', err);
      const fallbackUrl = type === 'pdf'
        ? api.getStudentPdfUrl(selectedSessionId, studentId)
        : type === 'excel'
        ? api.getStudentExcelUrl(selectedSessionId, studentId)
        : api.getStudentCsvUrl(selectedSessionId, studentId);
      window.open(fallbackUrl, '_blank');
    }
  };

  useEffect(() => {
    const fetchSessions = async () => {
      try {
        const res = await api.getSessions();
        setSessions(res.data);
        const querySess = searchParams.get('session');
        if (querySess) {
          setSelectedSessionId(Number(querySess));
        } else if (res.data.length > 0) {
          setSelectedSessionId(res.data[0].id);
        }
      } catch (err) {
        console.error(err);
      }
    };
    fetchSessions();
  }, [searchParams]);

  useEffect(() => {
    if (selectedSessionId) {
      setLoading(true);
      Promise.all([
        api.getClassDashboard(selectedSessionId),
        api.getSessionTracks(selectedSessionId)
      ])
        .then(([dashRes, trackRes]) => {
          setDashboardData(dashRes.data);
          setSessionTracks(trackRes.data);
        })
        .catch(console.error)
        .finally(() => setLoading(false));
    }
  }, [selectedSessionId]);

  // Format expression data for Recharts
  const expressionChartData = dashboardData?.expressions_breakdown
    ? Object.entries(dashboardData.expressions_breakdown).map(([name, count]) => ({
        name,
        observations: count,
      }))
    : [];

  return (
    <div className="space-y-6">
      {/* Session Selector & Export Bar */}
      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center">
            <BarChart3 className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-slate-800">Classroom Activity Analytics & Reports</h2>
            <p className="text-[11px] text-slate-500">Comprehensive class dashboard, observation summaries, and downloadable audit logs</p>
          </div>
        </div>

        {/* Controls and Export Downloads */}
        <div className="flex items-center gap-2 flex-wrap">
          <select
            value={selectedSessionId || ''}
            onChange={(e) => setSelectedSessionId(Number(e.target.value))}
            className="text-xs bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-slate-700 outline-none"
          >
            {sessions.map((s) => (
              <option key={s.id} value={s.id}>
                {s.session_name} ({s.session_type})
              </option>
            ))}
          </select>

          {selectedSessionId && (
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => handleDownload('pdf')}
                disabled={downloading !== null}
                className="flex items-center gap-1.5 px-3 py-2 bg-blue-50 text-blue-700 hover:bg-blue-100 disabled:opacity-60 rounded-lg text-xs font-semibold border border-blue-200 transition shadow-sm"
              >
                <FileText className="w-3.5 h-3.5" />
                <span>{downloading === 'pdf' ? 'Generating PDF...' : 'Class PDF'}</span>
              </button>

              <button
                type="button"
                onClick={() => handleDownload('excel')}
                disabled={downloading !== null}
                className="flex items-center gap-1.5 px-3 py-2 bg-emerald-50 text-emerald-700 hover:bg-emerald-100 disabled:opacity-60 rounded-lg text-xs font-semibold border border-emerald-200 transition shadow-sm"
              >
                <FileSpreadsheet className="w-3.5 h-3.5" />
                <span>{downloading === 'excel' ? 'Exporting Excel...' : 'Excel Report'}</span>
              </button>

              <button
                type="button"
                onClick={() => handleDownload('csv')}
                disabled={downloading !== null}
                className="flex items-center gap-1.5 px-3 py-2 bg-slate-50 text-slate-700 hover:bg-slate-100 disabled:opacity-60 rounded-lg text-xs font-semibold border border-slate-200 transition shadow-sm"
              >
                <Download className="w-3.5 h-3.5" />
                <span>{downloading === 'csv' ? 'Exporting CSV...' : 'CSV Logs'}</span>
              </button>
            </div>
          )}
        </div>
      </div>

      {loading ? (
        <div className="p-12 text-center text-xs text-slate-400">Loading observation analytics...</div>
      ) : !dashboardData ? (
        <div className="p-12 text-center text-xs text-slate-400">No session data available</div>
      ) : (
        <>
          {/* Key Metric Cards Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3.5">
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Total Enrolled</p>
              <p className="text-xl font-bold text-slate-900 mt-1">{dashboardData.total_enrolled_students}</p>
              <p className="text-[10px] text-slate-500 mt-0.5">Roster Count</p>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Detected in Video</p>
              <p className="text-xl font-bold text-blue-600 mt-1">{dashboardData.total_students_detected}</p>
              <p className="text-[10px] text-slate-500 mt-0.5">{dashboardData.identified_students_count} ID'd / {dashboardData.unknown_students_count} Unknown</p>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Looking Away</p>
              <p className="text-xl font-bold text-slate-800 mt-1">{dashboardData.looking_away_observations}</p>
              <p className="text-[10px] text-slate-500 mt-0.5">Head turned episodes</p>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Visible Phones</p>
              <p className="text-xl font-bold text-rose-600 mt-1">{dashboardData.visible_phone_detections}</p>
              <p className="text-[10px] text-rose-500 mt-0.5">Visually confirmed</p>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Concealed Cues</p>
              <p className="text-xl font-bold text-amber-600 mt-1">{dashboardData.concealed_phone_observations}</p>
              <p className="text-[10px] text-amber-500 mt-0.5">Unconfirmed pattern</p>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Fatigue Cues</p>
              <p className="text-xl font-bold text-indigo-600 mt-1">{dashboardData.fatigue_observations}</p>
              <p className="text-[10px] text-slate-500 mt-0.5">Tiredness / Nodding</p>
            </div>
          </div>

          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
            {/* Timeline Activity Chart */}
            <div className="lg:col-span-7 bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-3">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">Classroom Activity Patterns Over Time</h3>
                  <p className="text-[11px] text-slate-500">Temporal distribution of looking forward, away, and downward cues</p>
                </div>
              </div>

              <div className="h-64 w-full">
                {dashboardData.activity_timeline.length === 0 ? (
                  <div className="h-full flex items-center justify-center text-xs text-slate-400">
                    No timeline activity points recorded
                  </div>
                ) : (
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={dashboardData.activity_timeline} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                      <XAxis dataKey="time" tick={{ fontSize: 10 }} />
                      <YAxis tick={{ fontSize: 10 }} />
                      <Tooltip contentStyle={{ fontSize: 11, borderRadius: 8 }} />
                      <Legend wrapperStyle={{ fontSize: 11 }} />
                      <Area type="monotone" dataKey="looking_forward" name="Looking Forward" stroke="#10b981" fill="#d1fae5" />
                      <Area type="monotone" dataKey="looking_away" name="Looking Away" stroke="#6366f1" fill="#e0e7ff" />
                      <Area type="monotone" dataKey="downward_gaze" name="Downward Gaze" stroke="#f59e0b" fill="#fef3c7" />
                    </AreaChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>

            {/* Expression Breakdown Chart */}
            <div className="lg:col-span-5 bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-3">
              <div>
                <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">Observed Facial Expressions</h3>
                <p className="text-[11px] text-slate-500">Visual expression patterns (Neutral, Bored, Confused, Happy)</p>
              </div>

              <div className="h-64 w-full">
                {expressionChartData.length === 0 ? (
                  <div className="h-full flex items-center justify-center text-xs text-slate-400">
                    No facial expressions observable
                  </div>
                ) : (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={expressionChartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                      <XAxis dataKey="name" tick={{ fontSize: 10 }} />
                      <YAxis tick={{ fontSize: 10 }} />
                      <Tooltip contentStyle={{ fontSize: 11, borderRadius: 8 }} />
                      <Bar dataKey="observations" name="Count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>
          </div>

          {/* Student Roster & Tracking Details Table */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
            <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
              <div>
                <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">Observed Students Roster</h3>
                <p className="text-[11px] text-slate-500">Click on any enrolled student to view individual profile & activity history</p>
              </div>
              <span className="text-xs font-semibold text-slate-500">{sessionTracks.length} Total Tracks</span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-slate-500 border-b border-slate-200 font-medium">
                  <tr>
                    <th className="px-5 py-3">Student / Track ID</th>
                    <th className="px-5 py-3">Roll Number</th>
                    <th className="px-5 py-3">Recognition Status</th>
                    <th className="px-5 py-3">Confidence</th>
                    <th className="px-5 py-3">Monitoring Duration</th>
                    <th className="px-5 py-3 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700">
                  {sessionTracks.map((t) => (
                    <tr key={t.track_id} className="hover:bg-slate-50/60 transition">
                      <td className="px-5 py-3 font-semibold text-slate-900 flex items-center gap-2">
                        <div className="w-6 h-6 rounded-full bg-slate-100 flex items-center justify-center font-bold text-[10px] text-slate-600">
                          {t.student_name[0]}
                        </div>
                        <span>{t.student_name}</span>
                      </td>
                      <td className="px-5 py-3 font-mono">{t.roll_number || '-'}</td>
                      <td className="px-5 py-3">
                        <span
                          className={`inline-block px-2 py-0.5 rounded text-[10px] font-semibold ${
                            !t.is_unknown
                              ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                              : 'bg-amber-50 text-amber-700 border border-amber-200'
                          }`}
                        >
                          {!t.is_unknown ? 'RECOGNIZED' : 'UNKNOWN'}
                        </span>
                      </td>
                      <td className="px-5 py-3 font-mono">{(t.recognition_confidence * 100).toFixed(1)}%</td>
                      <td className="px-5 py-3 font-mono">{t.total_duration}s</td>
                      <td className="px-5 py-3 text-right">
                        {t.student_id ? (
                          <div className="flex items-center justify-end gap-1.5">
                            <button
                              onClick={() => navigate(`/student-report?session=${selectedSessionId}&student=${t.student_id}`)}
                              className="inline-flex items-center gap-1 px-2.5 py-1 bg-indigo-50 text-indigo-700 hover:bg-indigo-100 rounded font-semibold text-[11px] transition"
                            >
                              <span>Profile</span>
                              <ArrowRight className="w-3 h-3" />
                            </button>
                            <button
                              type="button"
                              onClick={() => handleStudentDownload(t.student_id, t.roll_number, 'pdf')}
                              title="Download Student PDF"
                              className="inline-flex items-center gap-1 px-2 py-1 bg-blue-50 text-blue-700 hover:bg-blue-100 rounded font-semibold text-[11px] border border-blue-200 transition"
                            >
                              <FileText className="w-3 h-3" />
                              <span>PDF</span>
                            </button>
                            <button
                              type="button"
                              onClick={() => handleStudentDownload(t.student_id, t.roll_number, 'excel')}
                              title="Download Student Excel"
                              className="inline-flex items-center gap-1 px-2 py-1 bg-emerald-50 text-emerald-700 hover:bg-emerald-100 rounded font-semibold text-[11px] border border-emerald-200 transition"
                            >
                              <FileSpreadsheet className="w-3 h-3" />
                              <span>Excel</span>
                            </button>
                          </div>
                        ) : (
                          <span className="text-slate-400 text-[11px]">Unregistered</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
};

