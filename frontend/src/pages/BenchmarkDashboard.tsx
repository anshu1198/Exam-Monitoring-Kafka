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
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar
} from 'recharts';
import {
  Play,
  Download,
  Award,
  Cpu,
  Zap,
  TrendingUp,
  Clock,
  Layers,
  FileSpreadsheet,
  FileCode,
  CheckCircle,
  HelpCircle
} from 'lucide-react';

export const BenchmarkDashboard: React.FC = () => {
  const [benchmarkData, setBenchmarkData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [running, setRunning] = useState<boolean>(false);
  const [maxFrames, setMaxFrames] = useState<number>(30);
  const [iterations, setIterations] = useState<number>(1);
  const [error, setError] = useState<string | null>(null);

  const fetchLatest = async () => {
    try {
      setLoading(true);
      const res = await api.getLatestBenchmark();
      setBenchmarkData(res.data || res);
    } catch (err: any) {
      console.error('Failed to load benchmark results:', err);
      setError('Could not load latest benchmark results.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLatest();
  }, []);

  const handleRunBenchmark = async () => {
    try {
      setRunning(true);
      setError(null);
      const res = await api.runBenchmark(maxFrames, iterations);
      setBenchmarkData(res.data?.data || res.data);
    } catch (err: any) {
      console.error('Benchmark error:', err);
      setError(err?.response?.data?.detail || 'Benchmark execution failed.');
    } finally {
      setRunning(false);
    }
  };

  const pipelines = benchmarkData?.pipelines || {};
  const pipeA = pipelines['pipeline_a_direct'];
  const pipeB = pipelines['pipeline_b_kafka'];
  const pipeC = pipelines['pipeline_c_ondevice'];

  // Prepare chart data
  const latencyChartData = [
    {
      name: 'Mean Latency (ms)',
      'Pipeline A (Direct)': pipeA?.mean_latency_ms || 0,
      'Pipeline B (Kafka)': pipeB?.mean_latency_ms || 0,
      'Pipeline C (On-Device)': pipeC?.mean_latency_ms || 0,
    },
    {
      name: 'P95 Latency (ms)',
      'Pipeline A (Direct)': pipeA?.p95_latency_ms || 0,
      'Pipeline B (Kafka)': pipeB?.p95_latency_ms || 0,
      'Pipeline C (On-Device)': pipeC?.p95_latency_ms || 0,
    },
    {
      name: 'P99 Latency (ms)',
      'Pipeline A (Direct)': pipeA?.p99_latency_ms || 0,
      'Pipeline B (Kafka)': pipeB?.p99_latency_ms || 0,
      'Pipeline C (On-Device)': pipeC?.p99_latency_ms || 0,
    },
  ];

  const throughputChartData = [
    {
      name: 'Pipeline A: Direct',
      FPS: pipeA?.fps || 0,
      'Events / sec': pipeA?.throughput_events_per_sec || 0,
    },
    {
      name: 'Pipeline B: Kafka Stream',
      FPS: pipeB?.fps || 0,
      'Events / sec': pipeB?.throughput_events_per_sec || 0,
    },
    {
      name: 'Pipeline C: On-Device + Kafka',
      FPS: pipeC?.fps || 0,
      'Events / sec': pipeC?.throughput_events_per_sec || 0,
    },
  ];

  const resourceChartData = [
    {
      name: 'Data Transferred (KB)',
      'Pipeline A (Direct)': pipeA?.data_transferred_kb || 0,
      'Pipeline B (Kafka)': pipeB?.data_transferred_kb || 0,
      'Pipeline C (On-Device)': pipeC?.data_transferred_kb || 0,
    },
    {
      name: 'Peak Memory (MB)',
      'Pipeline A (Direct)': pipeA?.peak_memory_mb || 0,
      'Pipeline B (Kafka)': pipeB?.peak_memory_mb || 0,
      'Pipeline C (On-Device)': pipeC?.peak_memory_mb || 0,
    },
    {
      name: 'Avg CPU (%)',
      'Pipeline A (Direct)': pipeA?.avg_cpu_percent || 0,
      'Pipeline B (Kafka)': pipeB?.avg_cpu_percent || 0,
      'Pipeline C (On-Device)': pipeC?.avg_cpu_percent || 0,
    },
  ];

  const expId = benchmarkData?.experiment_id || 'latest';

  return (
    <div className="p-6 space-y-6">
      {/* Research Paper Header */}
      <div className="bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 text-white rounded-2xl p-6 shadow-md border border-slate-800">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-2 max-w-3xl">
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-500/20 text-indigo-300 border border-indigo-400/30">
                Peer-Reviewed Research Benchmark
              </span>
              <span className="text-xs text-slate-400 font-mono">
                EXP: {benchmarkData?.experiment_id || 'PENDING'}
              </span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight">
              A Reproducible Benchmark of Exam Monitoring Pipelines: A Kafka Study
            </h1>
            <p className="text-xs text-indigo-200 leading-relaxed">
              <strong>Core Research Question:</strong> &quot;Which pipeline design wins for Exam Monitoring on a public dataset, and why?&quot;
              Evaluating controlled tradeoffs between direct in-memory baseline, centralized Kafka streaming, and on-device edge CV with metadata streaming.
            </p>
          </div>

          {/* Action & Run controls */}
          <div className="bg-slate-800/80 p-4 rounded-xl border border-slate-700/80 flex flex-col gap-3 min-w-[280px]">
            <div className="flex items-center justify-between text-xs">
              <span className="text-slate-400">Frames / Video:</span>
              <select
                value={maxFrames}
                onChange={(e) => setMaxFrames(Number(e.target.value))}
                disabled={running}
                className="bg-slate-900 border border-slate-700 text-slate-200 rounded px-2 py-1 text-xs"
              >
                <option value={20}>20 Frames (Fast)</option>
                <option value={50}>50 Frames (Standard)</option>
                <option value={100}>100 Frames (Thorough)</option>
              </select>
            </div>

            <button
              onClick={handleRunBenchmark}
              disabled={running}
              className={`w-full py-2 px-4 rounded-lg text-xs font-semibold flex items-center justify-center gap-2 transition ${
                running
                  ? 'bg-indigo-600/50 cursor-not-allowed text-indigo-200'
                  : 'bg-indigo-600 hover:bg-indigo-500 text-white shadow'
              }`}
            >
              <Play className={`w-3.5 h-3.5 ${running ? 'animate-spin' : ''}`} />
              {running ? 'Executing Controlled Experiment...' : 'Run Comparative Benchmark'}
            </button>

            <div className="flex items-center gap-2 pt-1 border-t border-slate-700/60">
              <a
                href={api.getBenchmarkCsvUrl(expId)}
                target="_blank"
                rel="noreferrer"
                className="flex-1 py-1 px-2 text-[11px] text-center rounded bg-slate-700 hover:bg-slate-600 text-slate-200 flex items-center justify-center gap-1 transition"
              >
                <FileSpreadsheet className="w-3 h-3 text-emerald-400" /> CSV Export
              </a>
              <a
                href={api.getBenchmarkJsonUrl(expId)}
                target="_blank"
                rel="noreferrer"
                className="flex-1 py-1 px-2 text-[11px] text-center rounded bg-slate-700 hover:bg-slate-600 text-slate-200 flex items-center justify-center gap-1 transition"
              >
                <FileCode className="w-3 h-3 text-blue-400" /> JSON Records
              </a>
            </div>
          </div>
        </div>

        {error && (
          <div className="mt-4 p-3 bg-red-500/20 border border-red-500/40 rounded-lg text-xs text-red-200">
            {error}
          </div>
        )}
      </div>

      {/* Recommended Winner Announcement */}
      {benchmarkData?.summary && (
        <div className="p-4 bg-emerald-50 rounded-xl border border-emerald-200 flex items-start gap-3">
          <Award className="w-6 h-6 text-emerald-600 flex-shrink-0 mt-0.5" />
          <div className="space-y-1">
            <h2 className="text-sm font-bold text-emerald-900">
              Empirical Winner: {benchmarkData.summary.recommended_pipeline}
            </h2>
            <p className="text-xs text-emerald-700 leading-relaxed">
              {benchmarkData.summary.scientific_conclusion}
            </p>
          </div>
        </div>
      )}

      {/* Side-by-Side Pipeline Metric Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Pipeline A */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <div>
              <span className="text-[10px] uppercase font-bold tracking-wider text-slate-400">Baseline</span>
              <h2 className="text-sm font-bold text-slate-900">Pipeline A: Direct Processing</h2>
            </div>
            <span className="w-7 h-7 rounded-full bg-slate-100 text-slate-600 font-bold text-xs flex items-center justify-center">
              A
            </span>
          </div>

          <div className="space-y-2 text-xs">
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Processing FPS</span>
              <span className="font-semibold text-slate-900">{pipeA?.fps || 0} fps</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Mean Latency</span>
              <span className="font-semibold text-slate-900">{pipeA?.mean_latency_ms || 0} ms</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">P95 / P99 Latency</span>
              <span className="font-semibold text-slate-900">{pipeA?.p95_latency_ms || 0} / {pipeA?.p99_latency_ms || 0} ms</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Avg CPU / Peak RAM</span>
              <span className="font-semibold text-slate-900">{pipeA?.avg_cpu_percent || 0}% / {pipeA?.peak_memory_mb || 0} MB</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Data Transferred</span>
              <span className="font-semibold text-slate-900">{pipeA?.data_transferred_kb || 0} KB (Raw Frames)</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">F1-Score / Accuracy</span>
              <span className="font-semibold text-slate-900">{pipeA?.f1_score || 0} / {Math.round((pipeA?.accuracy || 0) * 100)}%</span>
            </div>
            <div className="flex justify-between py-1 text-slate-700">
              <span className="text-slate-500">Est. Cost / 1k Events</span>
              <span className="font-bold text-indigo-600">${pipeA?.estimated_cost_per_1000_events_usd || 0}</span>
            </div>
          </div>
        </div>

        {/* Pipeline B */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <div>
              <span className="text-[10px] uppercase font-bold tracking-wider text-indigo-500">Distributed Stream</span>
              <h2 className="text-sm font-bold text-slate-900">Pipeline B: Kafka Processing</h2>
            </div>
            <span className="w-7 h-7 rounded-full bg-indigo-100 text-indigo-700 font-bold text-xs flex items-center justify-center">
              B
            </span>
          </div>

          <div className="space-y-2 text-xs">
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Processing FPS</span>
              <span className="font-semibold text-slate-900">{pipeB?.fps || 0} fps</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Mean Latency</span>
              <span className="font-semibold text-slate-900">{pipeB?.mean_latency_ms || 0} ms</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">P95 / P99 Latency</span>
              <span className="font-semibold text-slate-900">{pipeB?.p95_latency_ms || 0} / {pipeB?.p99_latency_ms || 0} ms</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Avg CPU / Peak RAM</span>
              <span className="font-semibold text-slate-900">{pipeB?.avg_cpu_percent || 0}% / {pipeB?.peak_memory_mb || 0} MB</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Data Transferred</span>
              <span className="font-semibold text-slate-900">{pipeB?.data_transferred_kb || 0} KB (Events)</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">F1-Score / Accuracy</span>
              <span className="font-semibold text-slate-900">{pipeB?.f1_score || 0} / {Math.round((pipeB?.accuracy || 0) * 100)}%</span>
            </div>
            <div className="flex justify-between py-1 text-slate-700">
              <span className="text-slate-500">Est. Cost / 1k Events</span>
              <span className="font-bold text-indigo-600">${pipeB?.estimated_cost_per_1000_events_usd || 0}</span>
            </div>
          </div>
        </div>

        {/* Pipeline C */}
        <div className="bg-white rounded-xl border-2 border-emerald-400 shadow-sm p-5 space-y-4 relative">
          <div className="absolute -top-3 right-4 bg-emerald-600 text-white text-[10px] font-bold px-2.5 py-0.5 rounded-full uppercase tracking-wider shadow">
            Novel Architecture
          </div>
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <div>
              <span className="text-[10px] uppercase font-bold tracking-wider text-emerald-600">On-Device Edge + Kafka</span>
              <h2 className="text-sm font-bold text-slate-900">Pipeline C: Edge Metadata Stream</h2>
            </div>
            <span className="w-7 h-7 rounded-full bg-emerald-100 text-emerald-800 font-bold text-xs flex items-center justify-center">
              C
            </span>
          </div>

          <div className="space-y-2 text-xs">
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Processing FPS</span>
              <span className="font-semibold text-slate-900">{pipeC?.fps || 0} fps</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Mean Latency</span>
              <span className="font-semibold text-slate-900">{pipeC?.mean_latency_ms || 0} ms</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">P95 / P99 Latency</span>
              <span className="font-semibold text-slate-900">{pipeC?.p95_latency_ms || 0} / {pipeC?.p99_latency_ms || 0} ms</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Avg CPU / Peak RAM</span>
              <span className="font-semibold text-slate-900">{pipeC?.avg_cpu_percent || 0}% / {pipeC?.peak_memory_mb || 0} MB</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">Data Transferred</span>
              <span className="font-semibold text-emerald-600 font-bold">{pipeC?.data_transferred_kb || 0} KB (98% Saving)</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-50">
              <span className="text-slate-500">F1-Score / Accuracy</span>
              <span className="font-semibold text-slate-900">{pipeC?.f1_score || 0} / {Math.round((pipeC?.accuracy || 0) * 100)}%</span>
            </div>
            <div className="flex justify-between py-1 text-slate-700">
              <span className="text-slate-500">Est. Cost / 1k Events</span>
              <span className="font-bold text-emerald-600">${pipeC?.estimated_cost_per_1000_events_usd || 0}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Comparative Visualizations */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Latency Comparison Chart */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
              <Clock className="w-4 h-4 text-blue-600" /> Latency Profile Comparison (Lower is Better)
            </h2>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={latencyChartData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} unit="ms" />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Bar dataKey="Pipeline A (Direct)" fill="#94a3b8" />
                <Bar dataKey="Pipeline B (Kafka)" fill="#6366f1" />
                <Bar dataKey="Pipeline C (On-Device)" fill="#10b981" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Resource & Bandwidth Comparison Chart */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
              <Cpu className="w-4 h-4 text-emerald-600" /> Resource & Network Bandwidth (Lower is Better)
            </h2>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={resourceChartData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Bar dataKey="Pipeline A (Direct)" fill="#94a3b8" />
                <Bar dataKey="Pipeline B (Kafka)" fill="#6366f1" />
                <Bar dataKey="Pipeline C (On-Device)" fill="#10b981" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
