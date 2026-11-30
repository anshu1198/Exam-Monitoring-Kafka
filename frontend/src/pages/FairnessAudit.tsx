import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';
import {
  Scale,
  Sun,
  Camera,
  EyeOff,
  AlertTriangle,
  CheckCircle2,
  FileText,
  Play,
  ShieldAlert,
  Info
} from 'lucide-react';

export const FairnessAudit: React.FC = () => {
  const [auditData, setAuditData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [running, setRunning] = useState<boolean>(false);
  const [writtenReport, setWrittenReport] = useState<string | null>(null);

  const fetchLatestAudit = async () => {
    try {
      setLoading(true);
      const res = await api.getLatestFairnessAudit();
      setAuditData(res.data || res);
    } catch (err) {
      console.error('Failed to load fairness audit:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLatestAudit();
  }, []);

  const handleRunAudit = async () => {
    try {
      setRunning(true);
      const res = await api.runFairnessAudit(25);
      setAuditData(res.data?.data || res.data);
    } catch (err) {
      console.error('Error running audit:', err);
    } finally {
      setRunning(false);
    }
  };

  // Prepare chart data for environmental conditions
  const lightingData = auditData?.dimension_summary?.lighting || {};
  const angleData = auditData?.dimension_summary?.camera_angle || {};

  const chartData = [
    ...Object.entries(lightingData).map(([key, val]: [string, any]) => ({
      name: `Light: ${key}`,
      'TPR (Recall)': Math.round((val.mean_tpr || 0) * 100),
      'FPR (%)': Math.round((val.mean_fpr || 0) * 100),
      'Failure Rate (%)': Math.round((val.mean_failure_rate || 0) * 100)
    })),
    ...Object.entries(angleData).map(([key, val]: [string, any]) => ({
      name: `Angle: ${key}`,
      'TPR (Recall)': Math.round((val.mean_tpr || 0) * 100),
      'FPR (%)': Math.round((val.mean_fpr || 0) * 100),
      'Failure Rate (%)': Math.round((val.mean_failure_rate || 0) * 100)
    }))
  ];

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">
              Ethical AI & Robustness Engine
            </span>
            <span className="text-xs text-slate-400 font-mono">
              AUDIT: {auditData?.audit_id || 'PENDING'}
            </span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 mt-1">
            Bias Auditing & Environmental Robustness
          </h1>
          <p className="text-sm text-slate-500">
            Empirical evaluation of detection disparity across lighting, camera angles, and occlusion conditions.
          </p>
        </div>

        <button
          onClick={handleRunAudit}
          disabled={running}
          className={`inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold rounded-lg shadow-sm text-white transition ${
            running ? 'bg-indigo-400 cursor-not-allowed' : 'bg-indigo-600 hover:bg-indigo-700'
          }`}
        >
          <Play className={`w-3.5 h-3.5 ${running ? 'animate-spin' : ''}`} />
          {running ? 'Evaluating Subgroups...' : 'Run Fairness Audit'}
        </button>
      </div>

      {/* Ethical Guardrail Disclaimer Box */}
      <div className="p-4 bg-blue-50 border border-blue-200 rounded-xl flex items-start gap-3">
        <Info className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
        <div className="text-xs text-blue-900 space-y-1">
          <p className="font-bold">Responsible AI Standards & Ethical Boundaries</p>
          <p className="text-blue-700 leading-relaxed">
            {auditData?.demographic_data_limitation_statement ||
              'No demographic attributes (e.g. race, gender, age) are inferred from facial geometry. Evaluation is strictly confined to objective physical variables: ambient illumination, camera angle, and physical occlusions.'}
          </p>
        </div>
      </div>

      {/* Disparity & Equalized Opportunity Indicators */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {auditData?.disparity_analysis?.map((disp: any, i: number) => {
          const pass = disp.meets_80_percent_rule;
          return (
            <div
              key={i}
              className={`p-4 rounded-xl border shadow-sm ${
                pass ? 'bg-white border-slate-200' : 'bg-amber-50/50 border-amber-200'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-slate-700 uppercase tracking-wider">
                  {disp.dimension.replace('_', ' ')}
                </span>
                <span
                  className={`inline-flex items-center gap-1 text-[11px] font-bold px-2 py-0.5 rounded-full ${
                    pass ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'
                  }`}
                >
                  {pass ? <CheckCircle2 className="w-3 h-3 text-emerald-600" /> : <AlertTriangle className="w-3 h-3 text-amber-600" />}
                  {pass ? '80% RULE PASS' : 'DISPARITY FLAGGED'}
                </span>
              </div>
              <div className="mt-2 space-y-1 text-xs">
                <div className="flex justify-between">
                  <span className="text-slate-500">Disparity Ratio:</span>
                  <span className="font-semibold text-slate-900">{disp.disparity_ratio}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Min TPR vs Max TPR:</span>
                  <span className="font-semibold text-slate-800">
                    {Math.round(disp.min_tpr * 100)}% vs {Math.round(disp.max_tpr * 100)}%
                  </span>
                </div>
                <p className="text-[11px] text-slate-500 pt-1 leading-snug">{disp.finding}</p>
              </div>
            </div>
          );
        })}
      </div>

      {/* Comparative Subgroup Charts */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
        <h2 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
          <Scale className="w-4 h-4 text-indigo-600" /> Subgroup Recall & False Positive Disparity Chart
        </h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} unit="%" />
              <Tooltip />
              <Legend wrapperStyle={{ fontSize: '11px' }} />
              <Bar dataKey="TPR (Recall)" fill="#10b981" />
              <Bar dataKey="FPR (%)" fill="#f59e0b" />
              <Bar dataKey="Failure Rate (%)" fill="#ef4444" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Subgroup Details Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-900">Empirical Subgroup Robustness Table</h2>
          <span className="text-xs text-slate-400">Standardized Ground-Truth Dataset</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-600">
            <thead className="bg-slate-50 text-slate-500 uppercase text-[10px] tracking-wider border-b border-slate-100">
              <tr>
                <th className="px-5 py-3 font-semibold">Subgroup Condition</th>
                <th className="px-5 py-3 font-semibold">Frames Evaluated</th>
                <th className="px-5 py-3 font-semibold">TPR (Recall)</th>
                <th className="px-5 py-3 font-semibold">FPR</th>
                <th className="px-5 py-3 font-semibold">FNR</th>
                <th className="px-5 py-3 font-semibold">F1-Score</th>
                <th className="px-5 py-3 font-semibold">Failure Rate</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {auditData?.dimension_summary &&
                Object.entries(auditData.dimension_summary).map(([dim, subgroups]: [string, any]) =>
                  Object.entries(subgroups).map(([sgName, metrics]: [string, any]) => (
                    <tr key={`${dim}-${sgName}`} className="hover:bg-slate-50/80 transition">
                      <td className="px-5 py-3 font-medium text-slate-900">
                        <span className="text-slate-400 capitalize">{dim.replace('_', ' ')}:</span> {sgName}
                      </td>
                      <td className="px-5 py-3">{metrics.sample_count}</td>
                      <td className="px-5 py-3 font-semibold text-emerald-600">{Math.round(metrics.mean_tpr * 100)}%</td>
                      <td className="px-5 py-3">{metrics.mean_fpr}</td>
                      <td className="px-5 py-3">{metrics.mean_fnr}</td>
                      <td className="px-5 py-3 font-semibold text-slate-800">{metrics.mean_f1}</td>
                      <td className="px-5 py-3 font-medium text-rose-600">{Math.round(metrics.mean_failure_rate * 100)}%</td>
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
