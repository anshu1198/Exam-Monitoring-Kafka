import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { api, BACKEND_URL } from '../services/api';
import { StudentReportData } from '../types';
import {
  FileText,
  Download,
  ArrowLeft,
  Clock,
  Eye,
  Smartphone,
  Moon,
  Smile,
  ShieldAlert,
  CheckCircle2,
  AlertTriangle,
  FileSpreadsheet
} from 'lucide-react';

export const StudentReport: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [report, setReport] = useState<StudentReportData | null>(null);
  const [loading, setLoading] = useState(true);

  const sessionId = Number(searchParams.get('session'));
  const studentId = Number(searchParams.get('student'));
  const navigate = useNavigate();
  const [downloading, setDownloading] = useState<string | null>(null);

  const handleDownload = async (type: 'pdf' | 'excel' | 'csv') => {
    if (!sessionId || !studentId) return;
    setDownloading(type);
    const roll = report?.student_info?.roll_number || studentId;
    try {
      if (type === 'pdf') {
        const filename = `student_report_${sessionId}_${roll}.pdf`;
        await api.downloadBlob(`/reports/session/${sessionId}/student/${studentId}/pdf`, filename);
      } else if (type === 'excel') {
        const filename = `student_report_${sessionId}_${roll}.xlsx`;
        await api.downloadBlob(`/reports/session/${sessionId}/student/${studentId}/excel`, filename);
      } else if (type === 'csv') {
        const filename = `student_events_${sessionId}_${roll}.csv`;
        await api.downloadBlob(`/reports/session/${sessionId}/student/${studentId}/csv`, filename);
      }
    } catch (err) {
      console.error('Download failed, using direct url fallback:', err);
      const fallbackUrl = type === 'pdf'
        ? api.getStudentPdfUrl(sessionId, studentId)
        : type === 'excel'
        ? api.getStudentExcelUrl(sessionId, studentId)
        : api.getStudentCsvUrl(sessionId, studentId);
      window.open(fallbackUrl, '_blank');
    } finally {
      setDownloading(null);
    }
  };

  useEffect(() => {
    if (sessionId && studentId) {
      setLoading(true);
      api.getStudentReport(sessionId, studentId)
        .then((res) => setReport(res.data))
        .catch(console.error)
        .finally(() => setLoading(false));
    }
  }, [sessionId, studentId]);

  if (loading) {
    return <div className="p-12 text-center text-xs text-slate-400">Loading student activity report...</div>;
  }

  if (!report) {
    return (
      <div className="p-12 text-center space-y-3">
        <p className="text-xs text-slate-500 font-semibold">Student report could not be loaded</p>
        <button
          onClick={() => navigate('/analytics')}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg text-xs font-medium"
        >
          Back to Class Analytics
        </button>
      </div>
    );
  }

  const { student_info, gaze_analysis, head_position_analysis, expression_summary, phone_observations, fatigue_observations, timeline_events } = report;

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Top Bar with Back and Download PDF */}
      <div className="flex items-center justify-between">
        <button
          onClick={() => navigate(`/analytics?session=${sessionId}`)}
          className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900 transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Session Analytics</span>
        </button>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => handleDownload('pdf')}
            disabled={downloading !== null}
            className="flex items-center gap-1.5 px-3.5 py-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-60 text-white rounded-lg text-xs font-semibold shadow-sm transition"
          >
            <FileText className="w-3.5 h-3.5" />
            <span>{downloading === 'pdf' ? 'Generating PDF...' : 'Download Student PDF'}</span>
          </button>

          <button
            type="button"
            onClick={() => handleDownload('excel')}
            disabled={downloading !== null}
            className="flex items-center gap-1.5 px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-60 text-white rounded-lg text-xs font-semibold shadow-sm transition"
          >
            <FileSpreadsheet className="w-3.5 h-3.5" />
            <span>{downloading === 'excel' ? 'Exporting Excel...' : 'Excel Summary'}</span>
          </button>

          <button
            type="button"
            onClick={() => handleDownload('csv')}
            disabled={downloading !== null}
            className="flex items-center gap-1.5 px-3 py-2 bg-slate-700 hover:bg-slate-600 disabled:opacity-60 text-white rounded-lg text-xs font-semibold shadow-sm transition"
          >
            <Download className="w-3.5 h-3.5" />
            <span>{downloading === 'csv' ? 'Exporting CSV...' : 'CSV Logs'}</span>
          </button>
        </div>
      </div>

      {/* Student Identity Card */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm flex flex-wrap items-center justify-between gap-6">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-2xl bg-blue-50 border border-blue-200 flex items-center justify-center text-xl font-bold text-blue-700 shadow-sm overflow-hidden">
            {student_info.photograph_path ? (
              <img
                src={`${BACKEND_URL}/uploads/students/${student_info.photograph_path.split('/').pop()}`}
                alt={student_info.name}
                className="w-full h-full object-cover"
                onError={(e) => {
                  (e.target as HTMLElement).style.display = 'none';
                }}
              />
            ) : (
              student_info.name[0]
            )}
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">{student_info.name}</h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Roll No: <b className="text-slate-800">{student_info.roll_number}</b> • Class: <b className="text-slate-800">{student_info.class_name} ({student_info.section})</b>
            </p>
            <div className="flex items-center gap-2 mt-2">
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                <CheckCircle2 className="w-3 h-3" />
                <span>{report.recognition_status} ({(report.recognition_confidence * 100).toFixed(1)}%)</span>
              </span>
              <span className="text-[11px] text-slate-400 font-mono">
                Duration: {report.monitoring_duration}s
              </span>
            </div>
          </div>
        </div>

        {/* Responsible AI Disclaimer Banner */}
        <div className="max-w-xs bg-slate-50 p-3 rounded-lg border border-slate-200 text-[11px] text-slate-600 space-y-1">
          <div className="flex items-center gap-1.5 text-amber-600 font-semibold">
            <ShieldAlert className="w-3.5 h-3.5" />
            <span>Assistive Teacher Tool</span>
          </div>
          <p className="leading-snug">
            AI observations are visual cues, not psychological diagnoses. Teachers make all final decisions.
          </p>
        </div>
      </div>

      {/* Primary Activity Status: ACTIVE or NOT ACTIVE Card */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
        <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-2">
          <span>Overall Student Activity Evaluation</span>
        </h3>

        {report.is_active !== false ? (
          <div className="p-4 bg-emerald-50 border border-emerald-300 rounded-xl flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-emerald-500 text-white flex items-center justify-center font-bold">
                <CheckCircle2 className="w-6 h-6" />
              </div>
              <div>
                <p className="text-[10px] font-bold text-emerald-800 uppercase tracking-wider">Session Result</p>
                <h4 className="text-xl font-black text-emerald-900">ACTIVE</h4>
                <p className="text-xs text-emerald-700">Student is engaged, following lesson instructions attentively.</p>
              </div>
            </div>
            <span className="px-3 py-1 bg-emerald-200 text-emerald-900 font-bold text-xs rounded-full">
              Engaged
            </span>
          </div>
        ) : (
          <div className="p-4 bg-rose-50 border border-rose-300 rounded-xl space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-rose-600 text-white flex items-center justify-center font-bold">
                  <AlertTriangle className="w-6 h-6" />
                </div>
                <div>
                  <p className="text-[10px] font-bold text-rose-800 uppercase tracking-wider">Session Result</p>
                  <h4 className="text-xl font-black text-rose-900">NOT ACTIVE</h4>
                  <p className="text-xs text-rose-700">Student disengagement patterns observed during this session.</p>
                </div>
              </div>
              <span className="px-3 py-1 bg-rose-200 text-rose-900 font-bold text-xs rounded-full">
                Attention Needed
              </span>
            </div>

            {report.reasons && report.reasons.length > 0 && (
              <div className="p-3 bg-white/90 border border-rose-200 rounded-lg space-y-1.5">
                <p className="text-xs font-bold text-rose-900 uppercase tracking-wider">
                  Primary Reasons ({report.reasons.length} points):
                </p>
                <ul className="text-xs text-slate-700 space-y-1">
                  {report.reasons.slice(0, 3).map((r, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <span className="font-bold text-rose-600 font-mono">{i + 1}.</span>
                      <span>{r}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Behavioral Observation Breakdown Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Gaze Direction Summary */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-3">
          <div className="flex items-center gap-2 text-xs font-bold text-slate-800 uppercase tracking-wider">
            <Eye className="w-4 h-4 text-blue-600" />
            <span>Gaze Direction Analysis</span>
          </div>
          <div className="space-y-2 text-xs text-slate-700">
            <div className="flex justify-between py-1 border-b border-slate-100">
              <span className="text-slate-500">Looking Forward (Board):</span>
              <span className="font-semibold text-emerald-600">{gaze_analysis.looking_forward_seconds}s</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-100">
              <span className="text-slate-500">Looking Away:</span>
              <span className="font-semibold text-indigo-600">{gaze_analysis.looking_away_seconds}s</span>
            </div>
            <div className="flex justify-between py-1">
              <span className="text-slate-500">Downward Gaze:</span>
              <span className="font-semibold text-amber-600">{gaze_analysis.downward_gaze_seconds}s</span>
            </div>
          </div>
        </div>

        {/* Visible Phone & Concealed Cues */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-3">
          <div className="flex items-center gap-2 text-xs font-bold text-slate-800 uppercase tracking-wider">
            <Smartphone className="w-4 h-4 text-rose-600" />
            <span>Device Interaction Cues</span>
          </div>
          <div className="space-y-2 text-xs text-slate-700">
            <div className="flex justify-between py-1 border-b border-slate-100">
              <span className="text-slate-500">Visible Phone Detections:</span>
              <span className="font-bold text-rose-600">{phone_observations.visible_phones}</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-100">
              <span className="text-slate-500">Concealed Interaction Cues:</span>
              <span className="font-bold text-amber-600">{phone_observations.concealed_cues}</span>
            </div>
            <p className="text-[10px] text-slate-400 italic pt-1">
              Concealed cues reflect repeated downward gaze + low hands without confirmed phone.
            </p>
          </div>
        </div>

        {/* Fatigue & Tiredness Cues */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-3">
          <div className="flex items-center gap-2 text-xs font-bold text-slate-800 uppercase tracking-wider">
            <Moon className="w-4 h-4 text-amber-600" />
            <span>Fatigue Observations</span>
          </div>
          <div className="space-y-2 text-xs text-slate-700">
            <div className="flex justify-between py-1 border-b border-slate-100">
              <span className="text-slate-500">Tiredness / Nodding Episodes:</span>
              <span className="font-bold text-slate-800">{fatigue_observations.fatigue_events}</span>
            </div>
            <p className="text-[10px] text-slate-400 italic pt-1">
              Calculated using continuous temporal thresholding (&gt;3.0s prolonged eye closure or head dropping).
            </p>
          </div>
        </div>
      </div>

      {/* Complete Timestamped Activity Timeline */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
          <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">Complete Timestamped Activity Timeline</h3>
          <span className="text-xs text-slate-500">{timeline_events.length} Recorded Events</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-500 border-b border-slate-200 font-medium">
              <tr>
                <th className="px-5 py-3">Time Window</th>
                <th className="px-5 py-3">Observed Activity</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3">Duration</th>
                <th className="px-5 py-3">Confidence</th>
                <th className="px-5 py-3">Evidence / Observational Notes</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {timeline_events.length === 0 ? (
                <tr>
                  <td colSpan={6} className="text-center py-8 text-slate-400">
                    No activity events recorded for this student yet.
                  </td>
                </tr>
              ) : (
                timeline_events.map((ev) => (
                  <tr key={ev.id} className="hover:bg-slate-50/60 transition">
                    <td className="px-5 py-3 font-mono text-[11px] font-semibold text-slate-900">
                      {ev.start_time.toFixed(1)}s - {ev.end_time.toFixed(1)}s
                    </td>
                    <td className="px-5 py-3 font-semibold capitalize text-slate-800">
                      {ev.activity_type.replace(/_/g, ' ')}
                    </td>
                    <td className="px-5 py-3">
                      <span
                        className={`inline-block px-2 py-0.5 rounded text-[10px] font-semibold ${
                          ev.event_status === 'CONFIRMED'
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                            : 'bg-amber-50 text-amber-700 border border-amber-200'
                        }`}
                      >
                        {ev.event_status}
                      </span>
                    </td>
                    <td className="px-5 py-3 font-mono">{ev.duration.toFixed(1)}s</td>
                    <td className="px-5 py-3 font-mono">{(ev.confidence_score * 100).toFixed(0)}%</td>
                    <td className="px-5 py-3 text-slate-600 text-[11px]">
                      {ev.notes || 'Normal observable visual pattern'}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
