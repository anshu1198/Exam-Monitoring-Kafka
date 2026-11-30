import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import {
  Settings2,
  ShieldCheck,
  Cpu,
  Sliders,
  CheckCircle2,
  Lock,
  Database,
  HardDrive,
  FolderOpen
} from 'lucide-react';

export const Settings: React.FC = () => {
  const [faceThreshold, setFaceThreshold] = useState(0.55);
  const [phoneThreshold, setPhoneThreshold] = useState(0.50);
  const [fatigueDuration, setFatigueDuration] = useState(2.0);
  const [frameSkip, setFrameSkip] = useState(2);
  const [dbInfo, setDbInfo] = useState<any>(null);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    const loadSettings = async () => {
      try {
        setLoading(true);
        const res = await api.getSettings();
        if (res.data) {
          if (res.data.faceThreshold) setFaceThreshold(res.data.faceThreshold);
          if (res.data.phoneThreshold) setPhoneThreshold(res.data.phoneThreshold);
          if (res.data.fatigueDuration) setFatigueDuration(res.data.fatigueDuration);
          if (res.data.frameSkip) setFrameSkip(res.data.frameSkip);
          if (res.data.databaseInfo) setDbInfo(res.data.databaseInfo);
        }
      } catch (err) {
        console.error('Failed to load system settings from database:', err);
      } finally {
        setLoading(false);
      }
    };
    loadSettings();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSaved(false);
    try {
      await api.saveSettings({
        faceThreshold,
        phoneThreshold,
        fatigueDuration,
        frameSkip
      });
      setSaved(true);
      setTimeout(() => setSaved(false), 2500);
    } catch (err) {
      console.error('Failed to save settings:', err);
      alert('Could not persist settings to SQLite database.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 pb-12">
      {/* Header */}
      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-slate-100 text-slate-700 flex items-center justify-center">
            <Settings2 className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-slate-800">System Settings & Database Architecture</h2>
            <p className="text-[11px] text-slate-500">Tune sensitivity scales, persistent parameters, and inspect database storage location</p>
          </div>
        </div>
      </div>

      {/* Database Location & Storage Details Card (Bug 14 Solution) */}
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-4">
        <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-2">
          <Database className="w-4 h-4 text-emerald-600" />
          <span>Local Database & Storage Location</span>
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-200 space-y-1">
            <div className="flex items-center gap-1.5 text-slate-500 font-medium">
              <HardDrive className="w-3.5 h-3.5 text-blue-600" />
              <span>Database Engine</span>
            </div>
            <p className="font-bold text-slate-900 text-sm">SQLite 3</p>
            <p className="text-[10px] text-slate-400 font-mono">Single-file ACID local store</p>
          </div>

          <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-200 space-y-1">
            <div className="flex items-center gap-1.5 text-slate-500 font-medium">
              <FolderOpen className="w-3.5 h-3.5 text-emerald-600" />
              <span>Database File</span>
            </div>
            <p className="font-bold text-slate-900 text-xs font-mono break-all">
              {dbInfo?.filename || 'classroom_monitoring.db'}
            </p>
            <p className="text-[10px] text-slate-500">
              Size: <span className="font-semibold text-slate-800">{dbInfo?.size_kb ?? '128'} KB</span>
            </p>
          </div>

          <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-200 space-y-1">
            <div className="flex items-center gap-1.5 text-slate-500 font-medium">
              <FolderOpen className="w-3.5 h-3.5 text-indigo-600" />
              <span>Media & Exports</span>
            </div>
            <p className="font-bold text-slate-900 text-xs font-mono">uploads/ & reports/</p>
            <p className="text-[10px] text-slate-400">PDFs and student images</p>
          </div>
        </div>

        <div className="p-3 bg-slate-100/80 rounded-lg border border-slate-200 text-[11px] font-mono text-slate-700">
          <span className="text-slate-400 font-sans font-semibold">Absolute Disk Path: </span>
          <span className="text-blue-700 font-semibold">{dbInfo?.path || 'database/classroom_monitoring.db'}</span>
        </div>
      </div>

      {/* Thresholds Form (Bug 13 Solution - Persistent in DB) */}
      <form onSubmit={handleSave} className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-5">
        <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-2">
          <Sliders className="w-4 h-4 text-blue-600" />
          <span>Computer Vision Inference Thresholds (Saved in SQLite)</span>
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 text-xs">
          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1">
              <span>Face Recognition Match Threshold (Cosine)</span>
              <span className="font-mono text-blue-600">{faceThreshold}</span>
            </div>
            <input
              type="range"
              min="0.30"
              max="0.85"
              step="0.05"
              value={faceThreshold}
              onChange={(e) => setFaceThreshold(parseFloat(e.target.value))}
              className="w-full accent-blue-600"
            />
            <p className="text-[11px] text-slate-400 mt-1">Lower threshold accepts wider angles; higher threshold requires strict identity match.</p>
          </div>

          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1">
              <span>Mobile Phone Confidence Threshold</span>
              <span className="font-mono text-blue-600">{phoneThreshold}</span>
            </div>
            <input
              type="range"
              min="0.30"
              max="0.80"
              step="0.05"
              value={phoneThreshold}
              onChange={(e) => setPhoneThreshold(parseFloat(e.target.value))}
              className="w-full accent-blue-600"
            />
            <p className="text-[11px] text-slate-400 mt-1">YOLOv8 confidence threshold required before classifying phone as visually visible (filters ID cards).</p>
          </div>

          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1">
              <span>Fatigue Continuous Duration Threshold</span>
              <span className="font-mono text-blue-600">{fatigueDuration}s</span>
            </div>
            <input
              type="range"
              min="1.0"
              max="6.0"
              step="0.5"
              value={fatigueDuration}
              onChange={(e) => setFatigueDuration(parseFloat(e.target.value))}
              className="w-full accent-blue-600"
            />
            <p className="text-[11px] text-slate-400 mt-1">Seconds of continuous eye closure before flagging drowsiness.</p>
          </div>

          <div>
            <div className="flex justify-between font-semibold text-slate-700 mb-1">
              <span>Frame Skipping Rate</span>
              <span className="font-mono text-blue-600">Every {frameSkip} frames</span>
            </div>
            <input
              type="range"
              min="1"
              max="5"
              step="1"
              value={frameSkip}
              onChange={(e) => setFrameSkip(parseInt(e.target.value))}
              className="w-full accent-blue-600"
            />
            <p className="text-[11px] text-slate-400 mt-1">Caches embeddings and YOLO inference to eliminate live webcam lag.</p>
          </div>
        </div>

        <div className="pt-3 border-t border-slate-100 flex items-center justify-between">
          {saved ? (
            <span className="inline-flex items-center gap-1.5 text-xs text-emerald-600 font-semibold">
              <CheckCircle2 className="w-4 h-4" />
              <span>Settings saved permanently to SQLite database!</span>
            </span>
          ) : <span />}

          <button
            type="submit"
            disabled={saving}
            className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold shadow-sm transition disabled:opacity-60"
          >
            {saving ? 'Saving...' : 'Save Parameters to Database'}
          </button>
        </div>
      </form>

      {/* Ethical AI & Biometric Safeguards Card */}
      <div className="bg-slate-900 text-white p-6 rounded-xl border border-slate-800 space-y-4 shadow-md">
        <div className="flex items-center gap-2 text-emerald-400 font-bold text-xs uppercase tracking-wider">
          <ShieldCheck className="w-4 h-4" />
          <span>Responsible AI & Student Privacy Safeguards</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs text-slate-300">
          <div className="p-3.5 bg-slate-800/80 rounded-lg border border-slate-700/60 space-y-1">
            <h4 className="font-semibold text-white flex items-center gap-1.5">
              <Lock className="w-3.5 h-3.5 text-blue-400" />
              <span>Informed Consent & Biometric Deletion</span>
            </h4>
            <p className="text-[11px] text-slate-400 leading-relaxed">
              Faces are only registered with explicit consent. Teachers retain immediate, one-click biometric purging for any student.
            </p>
          </div>

          <div className="p-3.5 bg-slate-800/80 rounded-lg border border-slate-700/60 space-y-1">
            <h4 className="font-semibold text-white flex items-center gap-1.5">
              <Cpu className="w-3.5 h-3.5 text-indigo-400" />
              <span>100% Local Inference Execution</span>
            </h4>
            <p className="text-[11px] text-slate-400 leading-relaxed">
              All neural networks (YuNet, SFace, FER+, YOLOv8) run on-premise without transmitting biometric video frames to external third parties.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
