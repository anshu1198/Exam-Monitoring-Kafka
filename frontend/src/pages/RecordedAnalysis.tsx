import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import { Classroom, MonitoringSession, ProcessingJob } from '../types';
import {
  UploadCloud,
  FileVideo,
  Play,
  CheckCircle2,
  AlertCircle,
  Loader2,
  BarChart3,
  Clock,
  ArrowRight
} from 'lucide-react';

export const RecordedAnalysis: React.FC = () => {
  const [classrooms, setClassrooms] = useState<Classroom[]>([]);
  const [selectedClassroomId, setSelectedClassroomId] = useState<number | ''>('');
  const [sessionName, setSessionName] = useState('');
  const [videoFile, setVideoFile] = useState<File | null>(null);
  
  const [activeSession, setActiveSession] = useState<MonitoringSession | null>(null);
  const [jobStatus, setJobStatus] = useState<ProcessingJob | null>(null);
  const [uploading, setUploading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [completed, setCompleted] = useState(false);

  const navigate = useNavigate();

  useEffect(() => {
    api.getClassrooms().then((res) => {
      setClassrooms(res.data);
      if (res.data.length > 0) {
        setSelectedClassroomId(res.data[0].id);
      }
    }).catch(console.error);
  }, []);

  // Poll job status if processing
  useEffect(() => {
    let interval: any = null;
    if (processing && activeSession) {
      interval = setInterval(async () => {
        try {
          const res = await api.getJobStatus(activeSession.id);
          setJobStatus(res.data);
          if (res.data.status === 'completed') {
            setProcessing(false);
            setCompleted(true);
            clearInterval(interval);
          } else if (res.data.status === 'failed') {
            setProcessing(false);
            alert(`Processing failed: ${res.data.error_message || 'Unknown error'}`);
            clearInterval(interval);
          }
        } catch (err) {
          console.error(err);
        }
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [processing, activeSession]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setVideoFile(file);
      if (!sessionName) {
        setSessionName(`Recorded - ${file.name.replace(/\.[^/.]+$/, '')}`);
      }
    }
  };

  const handleUploadAndProcess = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!videoFile || !selectedClassroomId) return;

    setUploading(true);
    try {
      // 1. Create Session
      const sessRes = await api.createSession({
        session_name: sessionName || `Analysis - ${new Date().toLocaleDateString()}`,
        classroom_id: Number(selectedClassroomId),
        session_type: 'recorded'
      });
      const session = sessRes.data;
      setActiveSession(session);

      // 2. Upload Video
      const formData = new FormData();
      formData.append('video', videoFile);
      await api.uploadVideo(session.id, formData);
      setUploading(false);

      // 3. Start Processing
      setProcessing(true);
      await api.startProcessing(session.id);
    } catch (err: any) {
      setUploading(false);
      setProcessing(false);
      console.error(err);
      alert('Upload failed: ' + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Title */}
      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center">
            <UploadCloud className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-slate-800">Recorded Classroom Video Analysis</h2>
            <p className="text-[11px] text-slate-500">Upload recorded classroom lectures for automated student activity detection & reports</p>
          </div>
        </div>
      </div>

      {/* Main Upload Card */}
      {!processing && !completed ? (
        <form onSubmit={handleUploadAndProcess} className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-5">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Target Classroom</label>
              <select
                value={selectedClassroomId}
                onChange={(e) => setSelectedClassroomId(Number(e.target.value))}
                className="w-full text-xs bg-slate-50 border border-slate-200 rounded-lg px-3 py-2.5 text-slate-800 outline-none focus:border-indigo-500"
              >
                {classrooms.map((c) => (
                  <option key={c.id} value={c.id}>{c.name} ({c.code}) - {c.student_count} Students</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Session Title</label>
              <input
                type="text"
                placeholder="e.g., Computer Vision Lecture 5 - Morning"
                value={sessionName}
                onChange={(e) => setSessionName(e.target.value)}
                className="w-full text-xs bg-slate-50 border border-slate-200 rounded-lg px-3 py-2.5 text-slate-800 outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          {/* Video Dropzone */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Classroom Video File</label>
            <div className="mt-1 border-2 border-dashed border-slate-300 rounded-xl p-8 text-center hover:bg-slate-50 transition cursor-pointer relative">
              <input
                type="file"
                accept="video/mp4,video/mov,video/avi,video/webm,video/*"
                onChange={handleFileChange}
                required
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
              />
              <FileVideo className="w-12 h-12 text-slate-400 mx-auto mb-2" />
              {videoFile ? (
                <div>
                  <p className="text-xs font-bold text-indigo-600">{videoFile.name}</p>
                  <p className="text-[11px] text-slate-500 mt-1">{(videoFile.size / (1024 * 1024)).toFixed(2)} MB</p>
                </div>
              ) : (
                <div>
                  <p className="text-xs font-semibold text-slate-700">Click or drag & drop classroom video here</p>
                  <p className="text-[11px] text-slate-400 mt-1">Supports MP4, MOV, AVI, WebM (Recorded lecture recordings)</p>
                </div>
              )}
            </div>
          </div>

          <div className="pt-2 flex justify-end">
            <button
              type="submit"
              disabled={uploading || !videoFile}
              className="flex items-center gap-2 px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold shadow-md transition disabled:opacity-50"
            >
              {uploading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Uploading Video File...</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-current" />
                  <span>Upload & Start Deep Analysis</span>
                </>
              )}
            </button>
          </div>
        </form>
      ) : null}

      {/* Processing Status Card */}
      {processing && (
        <div className="bg-white p-8 rounded-xl border border-slate-200 shadow-sm text-center space-y-4">
          <div className="w-14 h-14 bg-indigo-50 text-indigo-600 rounded-full flex items-center justify-center mx-auto animate-pulse">
            <Loader2 className="w-8 h-8 animate-spin" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-slate-800">Processing Classroom Video</h3>
            <p className="text-xs text-slate-500 mt-1">Running multi-person detection, face recognition, gaze, head pose & activity analysis...</p>
          </div>

          {/* Progress bar */}
          <div className="w-full max-w-md mx-auto space-y-2">
            <div className="w-full bg-slate-100 rounded-full h-3.5 overflow-hidden border border-slate-200">
              <div
                className="bg-indigo-600 h-full rounded-full transition-all duration-300"
                style={{ width: `${jobStatus?.progress_percent || 0}%` }}
              ></div>
            </div>
            <div className="flex justify-between text-xs font-mono text-slate-600">
              <span>Progress: <b>{jobStatus?.progress_percent || 0}%</b></span>
              <span>Speed: <b>{jobStatus?.current_fps || 0} FPS</b></span>
              <span>Frames: <b>{jobStatus?.processed_frames || 0} / {jobStatus?.total_frames || 0}</b></span>
            </div>
          </div>
        </div>
      )}

      {/* Completion Card */}
      {completed && activeSession && (
        <div className="bg-white p-8 rounded-xl border border-emerald-200 shadow-sm text-center space-y-4">
          <div className="w-14 h-14 bg-emerald-50 text-emerald-600 rounded-full flex items-center justify-center mx-auto">
            <CheckCircle2 className="w-8 h-8" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-800">Analysis Completed Successfully!</h3>
            <p className="text-xs text-slate-500 mt-1">
              All students tracked, expressions identified, and time-based activity timeline generated.
            </p>
          </div>

          <div className="flex justify-center gap-3 pt-2">
            <button
              onClick={() => navigate(`/analytics?session=${activeSession.id}`)}
              className="flex items-center gap-2 px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold shadow-md transition"
            >
              <BarChart3 className="w-4 h-4" />
              <span>View Class Activity Dashboard</span>
            </button>
            <button
              onClick={() => {
                setCompleted(false);
                setProcessing(false);
                setVideoFile(null);
                setActiveSession(null);
              }}
              className="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg text-xs font-medium transition"
            >
              Process Another Video
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

