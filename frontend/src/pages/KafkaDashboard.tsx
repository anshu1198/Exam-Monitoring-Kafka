import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import {
  Activity,
  Server,
  Layers,
  Zap,
  Clock,
  AlertTriangle,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
  Database,
  ArrowUpRight,
  ShieldCheck
} from 'lucide-react';

export const KafkaDashboard: React.FC = () => {
  const [statusData, setStatusData] = useState<any>(null);
  const [metricsData, setMetricsData] = useState<any>(null);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const fetchData = async () => {
    try {
      setRefreshing(true);
      const [resStatus, resMetrics, resAlerts] = await Promise.all([
        api.getKafkaStatus(),
        api.getKafkaMetrics(),
        api.getKafkaAlerts()
      ]);
      setStatusData(resStatus.data);
      setMetricsData(resMetrics.data);
      setAlerts(resAlerts.data.alerts || []);
    } catch (err) {
      console.error('Error fetching Kafka stats:', err);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 4000);
    return () => clearInterval(interval);
  }, []);

  const isBrokerOnline = statusData?.is_connected;

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-100 text-indigo-700">
              Distributed Streaming Engine
            </span>
            <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium ${
              isBrokerOnline ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'
            }`}>
              {isBrokerOnline ? <CheckCircle2 className="w-3 h-3 text-emerald-600" /> : <AlertCircle className="w-3 h-3 text-amber-600" />}
              {statusData?.broker_status || 'Checking...'}
            </span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 mt-1">Apache Kafka Cluster Telemetry</h1>
          <p className="text-sm text-slate-500">
            Real-time topic partitioning, event producer throughput, and consumer lag monitoring.
          </p>
        </div>

        <button
          onClick={fetchData}
          disabled={refreshing}
          className="inline-flex items-center gap-2 px-4 py-2 text-xs font-medium bg-white text-slate-700 border border-slate-300 rounded-lg shadow-sm hover:bg-slate-50 transition"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${refreshing ? 'animate-spin text-blue-600' : ''}`} />
          Refresh Metrics
        </button>
      </div>

      {/* Cluster Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 bg-white rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Cluster Bootstrap</p>
            <p className="text-sm font-mono font-semibold text-slate-800 mt-1 truncate max-w-[160px]">
              {statusData?.bootstrap_servers || 'localhost:9092'}
            </p>
            <span className="text-[11px] text-slate-400">Driver: {statusData?.client_type || 'confluent'}</span>
          </div>
          <div className="w-10 h-10 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
            <Server className="w-5 h-5" />
          </div>
        </div>

        <div className="p-4 bg-white rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Events Produced</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">
              {metricsData?.producer?.messages_sent ?? 0}
            </p>
            <span className="text-[11px] text-emerald-600 font-medium">Avg Latency: {metricsData?.producer?.avg_latency_ms || 0} ms</span>
          </div>
          <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center">
            <Zap className="w-5 h-5" />
          </div>
        </div>

        <div className="p-4 bg-white rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Events Consumed</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">
              {metricsData?.consumer?.messages_consumed ?? 0}
            </p>
            <span className="text-[11px] text-indigo-600 font-medium">Avg Process: {metricsData?.consumer?.avg_processing_latency_ms || 0} ms</span>
          </div>
          <div className="w-10 h-10 rounded-lg bg-purple-50 text-purple-600 flex items-center justify-center">
            <Activity className="w-5 h-5" />
          </div>
        </div>

        <div className="p-4 bg-white rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Dead Letter Queue</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">
              {metricsData?.producer?.dead_letter_count ?? 0}
            </p>
            <span className="text-[11px] text-emerald-600 font-medium">0 Unrecovered Failures</span>
          </div>
          <div className="w-10 h-10 rounded-lg bg-amber-50 text-amber-600 flex items-center justify-center">
            <AlertTriangle className="w-5 h-5" />
          </div>
        </div>
      </div>

      {/* Topics Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Layers className="w-4 h-4 text-blue-600" />
            <h2 className="text-sm font-semibold text-slate-900">Configured Exam Monitoring Topics</h2>
          </div>
          <span className="text-xs text-slate-400 font-medium">
            {statusData?.topics?.length || 0} Topics Registered
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-600">
            <thead className="bg-slate-50 text-slate-500 uppercase text-[10px] tracking-wider border-b border-slate-100">
              <tr>
                <th className="px-5 py-3 font-semibold">Topic Identifier</th>
                <th className="px-5 py-3 font-semibold">Partitions</th>
                <th className="px-5 py-3 font-semibold">Replication</th>
                <th className="px-5 py-3 font-semibold">Produced</th>
                <th className="px-5 py-3 font-semibold">Consumed</th>
                <th className="px-5 py-3 font-semibold">Consumer Lag</th>
                <th className="px-5 py-3 font-semibold">State</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {statusData?.topics?.map((topic: any) => (
                <tr key={topic.name} className="hover:bg-slate-50/80 transition">
                  <td className="px-5 py-3 font-mono font-medium text-slate-900">
                    {topic.name}
                  </td>
                  <td className="px-5 py-3">{topic.partitions}</td>
                  <td className="px-5 py-3">{topic.replication_factor}x</td>
                  <td className="px-5 py-3 font-semibold text-slate-800">{topic.produced_count}</td>
                  <td className="px-5 py-3 font-semibold text-slate-800">{topic.consumed_count}</td>
                  <td className="px-5 py-3">
                    <span className={`px-2 py-0.5 rounded text-[11px] font-medium ${
                      topic.lag > 0 ? 'bg-amber-100 text-amber-800' : 'bg-slate-100 text-slate-600'
                    }`}>
                      {topic.lag} msgs
                    </span>
                  </td>
                  <td className="px-5 py-3">
                    <span className="inline-flex items-center gap-1 text-[11px] text-emerald-600 font-medium">
                      <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                      ACTIVE
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Stream Alerts & Ethical Human Review */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Zap className="w-4 h-4 text-amber-500" />
              <h3 className="text-sm font-semibold text-slate-900">Kafka Stream Monitoring Alerts</h3>
            </div>
            <span className="text-[11px] bg-slate-100 text-slate-600 px-2 py-0.5 rounded-full font-medium">
              Topic: exam.alerts
            </span>
          </div>

          <div className="space-y-3 max-h-[300px] overflow-y-auto pr-1">
            {alerts.length === 0 ? (
              <p className="text-xs text-slate-400 py-6 text-center">No alerts triggered yet. Stream running normally.</p>
            ) : (
              alerts.map((al: any, i: number) => (
                <div key={i} className="p-3 rounded-lg border border-slate-200 bg-slate-50/70 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-800">{al.alert_type}</span>
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-amber-100 text-amber-800">
                      CONF: {Math.round(al.confidence * 100)}%
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-500">
                    Session #{al.session_id} | Track #{al.student_track_id} | Video TS: {al.video_timestamp}s
                  </p>
                  <div className="flex items-center gap-1.5 text-[11px] text-blue-700 bg-blue-50/90 p-1.5 rounded">
                    <ShieldCheck className="w-3.5 h-3.5 flex-shrink-0" />
                    <span>{al.ethical_disclaimer}</span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-4">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-blue-600" />
            <h3 className="text-sm font-semibold text-slate-900">Architecture Guarantees & Fallback</h3>
          </div>
          <div className="space-y-3 text-xs text-slate-600 leading-relaxed">
            <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <p className="font-semibold text-slate-800 mb-1">1. At-Least-Once Delivery & Deduplication</p>
              <p className="text-slate-500">
                Every event contains an immutable <code className="bg-slate-200 px-1 rounded">event_id</code> UUID token.
                Consumers deduplicate repeated events upon network reconnection.
              </p>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <p className="font-semibold text-slate-800 mb-1">2. Resilient In-Memory Fallback</p>
              <p className="text-slate-500">
                If the external Kafka broker is stopped, the pipeline automatically routes events into an in-memory
                priority buffer. The direct exam monitoring and computer vision pipeline never halts or crashes.
              </p>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <p className="font-semibold text-slate-800 mb-1">3. Human Review Safeguard</p>
              <p className="text-slate-500">
                Observational signals (gaze direction, phone cues) are published as informational alerts.
                No automated disqualification or penalty is enacted without human proctor verification.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
