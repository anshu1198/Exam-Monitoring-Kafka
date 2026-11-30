import React, { useState, useEffect, useRef } from 'react';
import { useSearchParams } from 'react-router-dom';
import { api, BACKEND_URL } from '../services/api';
import { Classroom, MonitoringSession, TrackedStudentLive } from '../types';
import {
  Video,
  Play,
  Pause,
  Square,
  Users,
  Eye,
  Smartphone,
  Moon,
  AlertCircle,
  Settings2,
  Maximize2,
  Minimize2,
  CheckCircle2,
  Camera,
  Layers
} from 'lucide-react';

export const LiveMonitoring: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [classrooms, setClassrooms] = useState<Classroom[]>([]);
  const [selectedClassroomId, setSelectedClassroomId] = useState<number | ''>('');
  const [cameraSource, setCameraSource] = useState('browser_webcam');
  const [currentSession, setCurrentSession] = useState<MonitoringSession | null>(null);
  
  const [isRunning, setIsRunning] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [showBoundingBoxes, setShowBoundingBoxes] = useState(true);
  const [isEnlarged, setIsEnlarged] = useState(false);
  
  const [trackedStudents, setTrackedStudents] = useState<TrackedStudentLive[]>([]);
  const [annotatedFrame, setAnnotatedFrame] = useState<string | null>(null);
  const [wsStatus, setWsStatus] = useState<'disconnected' | 'connected' | 'connecting'>('disconnected');

  // Browser webcam refs
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const sendIntervalRef = useRef<any>(null);
  const isSendingRef = useRef(false);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const loadClassrooms = async () => {
      try {
        const res = await api.getClassrooms();
        setClassrooms(res.data);
        if (res.data.length > 0) {
          setSelectedClassroomId(res.data[0].id);
        }
      } catch (err) {
        console.error(err);
      }
    };
    loadClassrooms();
  }, []);

  // Check if session passed in searchParams
  useEffect(() => {
    const sessId = searchParams.get('session');
    if (sessId) {
      api.getSession(Number(sessId)).then((res) => {
        setCurrentSession(res.data);
        setIsRunning(res.data.status === 'in_progress');
      }).catch(console.error);
    }
  }, [searchParams]);

  // Connect WebSocket when session is running (for backend camera streams)
  useEffect(() => {
    if (isRunning && currentSession && cameraSource !== 'browser_webcam') {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const wsUrl = `${protocol}//${window.location.host}/api/v1/ws/monitoring/${currentSession.id}`;
      
      setWsStatus('connecting');
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        setWsStatus('connected');
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.tracked_students) {
            setTrackedStudents(data.tracked_students);
          }
        } catch (e) {
          console.error('Error parsing WS message:', e);
        }
      };

      ws.onclose = () => {
        setWsStatus('disconnected');
      };

      return () => {
        ws.close();
      };
    } else {
      if (wsRef.current) {
        wsRef.current.close();
      }
      setWsStatus('disconnected');
    }
  }, [isRunning, currentSession, cameraSource]);

  // Clean up browser webcam on unmount
  useEffect(() => {
    return () => {
      if (sendIntervalRef.current) {
        clearInterval(sendIntervalRef.current);
      }
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
      }
    };
  }, []);

  const handleStart = async () => {
    if (!selectedClassroomId) return;
    try {
      let session = currentSession;
      if (!session) {
        const createRes = await api.createSession({
          session_name: `Live Monitoring - ${new Date().toLocaleTimeString()}`,
          classroom_id: Number(selectedClassroomId),
          session_type: 'live'
        });
        session = createRes.data;
        setCurrentSession(session);
      }

      await api.startLive(session.id, cameraSource);
      setIsRunning(true);
      setIsPaused(false);

      // Handle Laptop Browser Webcam
      if (cameraSource === 'browser_webcam') {
        setWsStatus('connected');
        try {
          const stream = await navigator.mediaDevices.getUserMedia({
            video: {
              width: { ideal: 640 },
              height: { ideal: 480 },
              facingMode: 'user'
            }
          });
          streamRef.current = stream;

          if (videoRef.current) {
            videoRef.current.srcObject = stream;
            await videoRef.current.play();
          }

          // Frame streaming loop (every 85ms ~ 12 FPS)
          const interval = setInterval(async () => {
            if (!videoRef.current || !canvasRef.current || isSendingRef.current) return;
            const video = videoRef.current;
            if (video.videoWidth === 0 || video.videoHeight === 0) return;

            isSendingRef.current = true;
            const canvas = canvasRef.current;
            
            // Fast proctoring resolution downscale (max 640x480) to eliminate video lag
            const maxW = 640;
            const maxH = 480;
            let targetW = video.videoWidth;
            let targetH = video.videoHeight;
            if (targetW > maxW) {
              targetH = Math.round((targetH * maxW) / targetW);
              targetW = maxW;
            }
            if (targetH > maxH) {
              targetW = Math.round((targetW * maxH) / targetH);
              targetH = maxH;
            }

            canvas.width = targetW;
            canvas.height = targetH;
            const ctx = canvas.getContext('2d');
            if (ctx) {
              ctx.drawImage(video, 0, 0, targetW, targetH);
              canvas.toBlob(async (blob) => {
                if (blob && session) {
                  try {
                    const fd = new FormData();
                    fd.append('file', blob, 'webcam_frame.jpg');
                    const res = await api.sendLiveFrame(session.id, fd);
                    if (res.data) {
                      if (res.data.annotated_frame) {
                        setAnnotatedFrame(res.data.annotated_frame);
                      }
                      if (res.data.tracked_students) {
                        setTrackedStudents(res.data.tracked_students);
                      }
                    }
                  } catch (err) {
                    console.error('Frame transfer error:', err);
                  } finally {
                    isSendingRef.current = false;
                  }
                } else {
                  isSendingRef.current = false;
                }
              }, 'image/jpeg', 0.75);
            } else {
              isSendingRef.current = false;
            }
          }, 85);

          sendIntervalRef.current = interval;

        } catch (mediaErr: any) {
          console.error("Camera access error:", mediaErr);
          alert("Could not access laptop webcam. Please grant camera permission in your browser.");
        }
      }

    } catch (err) {
      console.error('Failed to start live session:', err);
      alert('Could not start live stream. Please check camera connection.');
    }
  };

  const handlePause = async () => {
    if (!currentSession) return;
    try {
      await api.pauseLive(currentSession.id);
      setIsPaused(!isPaused);
    } catch (err) {
      console.error(err);
    }
  };

  const handleStop = async () => {
    if (sendIntervalRef.current) {
      clearInterval(sendIntervalRef.current);
      sendIntervalRef.current = null;
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }

    if (!currentSession) return;
    try {
      await api.stopLive(currentSession.id);
      setIsRunning(false);
      setIsPaused(false);
      setCurrentSession(null);
      setTrackedStudents([]);
      setAnnotatedFrame(null);
    } catch (err) {
      console.error(err);
    }
  };

  const identifiedCount = trackedStudents.filter(s => s.recognition_status === 'RECOGNIZED').length;
  const unknownCount = trackedStudents.filter(s => s.recognition_status === 'UNKNOWN').length;
  const phoneAlertsCount = trackedStudents.filter(s => s.phone_classification !== 'NOT_CONFIRMED').length;
  const fatigueAlertsCount = trackedStudents.filter(s => s.fatigue_status !== 'normal' || s.is_drowsy).length;

  return (
    <div className="space-y-5">
      {/* Hidden browser webcam elements */}
      <video ref={videoRef} playsInline autoPlay muted className="hidden" />
      <canvas ref={canvasRef} className="hidden" />

      {/* Header & Controls Bar */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
            <Video className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-slate-800">Live Classroom Video Monitoring</h2>
            <p className="text-[11px] text-slate-500">Simultaneous multi-student detection, tracking & behavioural observation</p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-2 flex-wrap">
          {!isRunning ? (
            <div className="flex items-center gap-2 flex-wrap">
              <select
                value={selectedClassroomId}
                onChange={(e) => setSelectedClassroomId(Number(e.target.value))}
                className="text-xs bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-slate-700 outline-none"
              >
                {classrooms.map((c) => (
                  <option key={c.id} value={c.id}>{c.name} ({c.code} - Sec {c.section || 'A'})</option>
                ))}
              </select>

              <select
                value={cameraSource}
                onChange={(e) => setCameraSource(e.target.value)}
                className="text-xs bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-slate-700 outline-none font-medium"
              >
                <option value="browser_webcam">💻 Laptop Built-in Camera (Webcam Direct - Recommended)</option>
                <option value="0">Default USB / Built-in Camera (Backend Index 0)</option>
                <option value="1">Secondary USB Camera (Backend Index 1)</option>
                <option value="test_stream">Classroom Simulation Feed (Multi-Student Demo)</option>
              </select>

              <button
                onClick={handleStart}
                className="flex items-center gap-1.5 px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold shadow-sm transition"
              >
                <Play className="w-3.5 h-3.5 fill-current" />
                <span>Start Monitoring</span>
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <button
                onClick={handlePause}
                className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium border transition ${
                  isPaused ? 'bg-amber-500 text-white border-amber-600' : 'bg-slate-100 text-slate-700 border-slate-300 hover:bg-slate-200'
                }`}
              >
                <Pause className="w-3.5 h-3.5 fill-current" />
                <span>{isPaused ? 'Resume' : 'Pause'}</span>
              </button>

              <button
                onClick={handleStop}
                className="flex items-center gap-1.5 px-3 py-2 bg-red-600 hover:bg-red-500 text-white rounded-lg text-xs font-semibold shadow-sm transition"
              >
                <Square className="w-3.5 h-3.5 fill-current" />
                <span>Stop</span>
              </button>
            </div>
          )}

          <button
            onClick={() => setShowBoundingBoxes(!showBoundingBoxes)}
            className={`px-3 py-2 text-xs rounded-lg border font-medium transition ${
              showBoundingBoxes ? 'bg-blue-50 text-blue-700 border-blue-200' : 'bg-slate-50 text-slate-500 border-slate-200'
            }`}
          >
            {showBoundingBoxes ? 'Bounding Boxes: On' : 'Bounding Boxes: Off'}
          </button>
        </div>
      </div>

      {/* Live Metrics Ribbon */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="bg-white p-3.5 rounded-xl border border-slate-200 shadow-sm flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center font-bold text-xs">
            <Users className="w-4 h-4" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-slate-400">Detected Students</p>
            <p className="text-base font-bold text-slate-800">{trackedStudents.length}</p>
          </div>
        </div>

        <div className="bg-white p-3.5 rounded-xl border border-slate-200 shadow-sm flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center font-bold text-xs">
            <CheckCircle2 className="w-4 h-4" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-slate-400">Identified / Unknown</p>
            <p className="text-base font-bold text-slate-800">{identifiedCount} <span className="text-xs font-normal text-slate-400">/ {unknownCount}</span></p>
          </div>
        </div>

        <div className="bg-white p-3.5 rounded-xl border border-slate-200 shadow-sm flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-rose-50 text-rose-600 flex items-center justify-center font-bold text-xs">
            <Smartphone className="w-4 h-4" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-slate-400">Phone Observations</p>
            <p className="text-base font-bold text-slate-800">{phoneAlertsCount}</p>
          </div>
        </div>

        <div className="bg-white p-3.5 rounded-xl border border-slate-200 shadow-sm flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-amber-50 text-amber-600 flex items-center justify-center font-bold text-xs">
            <Moon className="w-4 h-4" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-slate-400">Fatigue / Drowsy</p>
            <p className="text-base font-bold text-slate-800">{fatigueAlertsCount}</p>
          </div>
        </div>
      </div>

      {/* Main Grid: Video Stream on Left, Real-Time Student Activity Table on Right */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Video Screen */}
        <div className={`${isEnlarged ? 'fixed inset-4 z-50 shadow-2xl' : 'lg:col-span-7 min-h-[420px]'} bg-slate-900 rounded-xl overflow-hidden border border-slate-800 flex flex-col justify-between shadow-md relative transition-all`}>
          <div className="p-3 bg-slate-950/80 border-b border-slate-800 flex items-center justify-between text-xs text-white z-10">
            <div className="flex items-center gap-2">
              <span className={`w-2 h-2 rounded-full ${isRunning ? 'bg-red-500 animate-pulse' : 'bg-slate-500'}`}></span>
              <span className="font-semibold">
                {isRunning ? (isPaused ? 'PAUSED' : 'LIVE STREAM ACTIVE (MULTI-STUDENT)') : 'CAMERA STANDBY'}
              </span>
            </div>
            <div className="flex items-center gap-3 text-[11px] text-slate-400">
              <span>Mode: <b>{cameraSource === 'browser_webcam' ? 'Laptop Webcam' : (cameraSource === 'test_stream' ? 'Simulation' : 'Camera ' + cameraSource)}</b></span>
              <button
                onClick={() => setIsEnlarged(!isEnlarged)}
                title={isEnlarged ? "Minimize Feed" : "Enlarge Feed"}
                className="p-1 hover:bg-slate-800 rounded text-slate-300 hover:text-white transition flex items-center gap-1 bg-slate-800/80 px-2 py-0.5"
              >
                {isEnlarged ? <Minimize2 className="w-3.5 h-3.5" /> : <Maximize2 className="w-3.5 h-3.5" />}
                <span>{isEnlarged ? 'Minimize' : 'Enlarge'}</span>
              </button>
            </div>
          </div>

          {/* Video display */}
          <div className="flex-1 flex items-center justify-center bg-black relative overflow-hidden min-h-[360px]">
            {isRunning && currentSession ? (
              cameraSource === 'browser_webcam' ? (
                annotatedFrame ? (
                  <img
                    src={annotatedFrame}
                    alt="Live Multi-Student Feed"
                    className="w-full h-full object-contain"
                  />
                ) : (
                  <div className="text-center py-20 text-slate-400 space-y-2">
                    <Camera className="w-10 h-10 mx-auto text-blue-500 animate-bounce" />
                    <p className="text-xs font-semibold text-white">Opening laptop webcam...</p>
                    <p className="text-[11px] text-slate-500">Please click 'Allow' if Chrome prompts for camera access</p>
                  </div>
                )
              ) : (
                <img
                  src={`${BACKEND_URL}/api/v1/monitoring/live/${currentSession.id}/video-feed`}
                  alt="Live Classroom Feed"
                  className="w-full h-full object-contain"
                />
              )
            ) : (
              <div className="text-center py-20 text-slate-500">
                <Video className="w-12 h-12 mx-auto mb-2 text-slate-700" />
                <p className="text-xs font-medium">Monitoring is currently inactive</p>
                <p className="text-[11px] text-slate-600 mt-1">Select classroom, choose camera and click 'Start Monitoring'</p>
              </div>
            )}
          </div>

          <div className="p-2.5 bg-slate-950/90 border-t border-slate-800 text-[10px] text-slate-400 flex items-center justify-between">
            <span>YuNet Multi-Face Detection • SFace Biometric Recognition • YOLOv8 Device & Person Tracking</span>
            <span>Simultaneous Capacity: <b>Multiple Students</b></span>
          </div>
        </div>

        {/* Live Multi-Student Observation Table */}
        <div className="lg:col-span-5 bg-white rounded-xl border border-slate-200 shadow-sm flex flex-col overflow-hidden max-h-[560px]">
          <div className="p-3.5 border-b border-slate-100 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Users className="w-4 h-4 text-blue-600" />
              <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider">Live Student Observations</h3>
            </div>
            <span className="text-[10px] px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 font-bold">
              {trackedStudents.length} Detected
            </span>
          </div>

          <div className="flex-1 overflow-y-auto divide-y divide-slate-100">
            {trackedStudents.length === 0 ? (
              <div className="p-8 text-center text-slate-400 text-xs space-y-1">
                <p className="font-semibold text-slate-600">{isRunning ? 'Detecting students in camera view...' : 'No active student observations'}</p>
                <p className="text-[11px] text-slate-400">Position 1 or more students in front of the laptop camera</p>
              </div>
            ) : (
              trackedStudents.map((st) => {
                const isAct = st.is_active !== false;
                const lipLabel = st.is_talking ? 'Talking' : (st.lip_movement || 'Silent');
                const headLabel = st.head_position || 'Straight';
                const neckLabel = st.neck_position || 'Straight';
                const blinks = st.blink_count ?? 0;

                return (
                  <div key={st.track_id} className="p-3.5 hover:bg-slate-50 transition text-xs space-y-2">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-slate-900 text-xs">{st.student_name}</span>
                        <span
                          className={`text-[9px] px-1.5 py-0.5 rounded font-semibold ${
                            st.recognition_status === 'RECOGNIZED'
                              ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                              : 'bg-amber-50 text-amber-700 border border-amber-200'
                          }`}
                        >
                          {st.recognition_status}
                        </span>
                      </div>

                      {/* Active or Not Active status badge */}
                      <span
                        className={`text-[10px] px-2 py-0.5 rounded font-bold uppercase ${
                          isAct
                            ? 'bg-emerald-100 text-emerald-800 border border-emerald-300'
                            : 'bg-rose-100 text-rose-800 border border-rose-300'
                        }`}
                      >
                        {isAct ? 'ACTIVE' : 'NOT ACTIVE'}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 gap-x-2 gap-y-1 text-[11px] text-slate-600">
                      <div>
                        <span className="text-slate-400">Expression:</span> <b className="text-slate-800 capitalize">{st.expression}</b>
                      </div>
                      <div>
                        <span className="text-slate-400">Head:</span> <b className="text-slate-800">{headLabel}</b>
                      </div>
                      <div>
                        <span className="text-slate-400">Neck:</span> <b className="text-slate-800">{neckLabel}</b>
                      </div>
                      <div>
                        <span className="text-slate-400">Lip / Speech:</span>{' '}
                        <b
                          className={`capitalize px-1.5 py-0.5 rounded ${
                            st.is_talking
                              ? 'bg-blue-100 text-blue-700 font-bold'
                              : lipLabel === 'Yawning'
                              ? 'bg-purple-100 text-purple-700 font-bold'
                              : 'text-slate-700'
                          }`}
                        >
                          {lipLabel}
                        </b>
                      </div>
                      <div>
                        <span className="text-slate-400">Eye Openness:</span>{' '}
                        <b
                          className={`capitalize px-1.5 py-0.5 rounded ${
                            (st.eye_status || 'Open').toLowerCase() === 'closed'
                              ? 'bg-amber-100 text-amber-800 font-bold'
                              : 'text-slate-700'
                          }`}
                        >
                          {st.eye_status || 'Open'}
                        </b>
                      </div>
                      <div>
                        <span className="text-slate-400">Blinks Count:</span> <b className="text-blue-700 font-bold">{blinks}</b>
                      </div>
                    </div>

                    {/* Reasons if Not Active */}
                    {!isAct && st.inactivity_reasons && st.inactivity_reasons.length > 0 && (
                      <div className="p-2 bg-rose-50/80 border border-rose-200 rounded text-[10px] text-rose-800 space-y-0.5">
                        <p className="font-bold">Reasons ({st.inactivity_reasons.length} pts):</p>
                        {st.inactivity_reasons.slice(0, 3).map((r, i) => (
                          <p key={i}>• {r}</p>
                        ))}
                      </div>
                    )}

                    {/* Special Alert Tags */}
                    {(st.phone_classification !== 'NOT_CONFIRMED' || st.fatigue_status !== 'normal' || st.is_drowsy) && (
                      <div className="flex flex-wrap gap-1.5 pt-0.5">
                        {st.phone_classification !== 'NOT_CONFIRMED' && (
                          <span className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded bg-rose-50 text-rose-700 border border-rose-200 font-medium">
                            <Smartphone className="w-3 h-3" />
                            <span>{st.phone_classification.replace(/_/g, ' ')}</span>
                          </span>
                        )}
                        {(st.fatigue_status !== 'normal' || st.is_drowsy) && (
                          <span className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded bg-amber-50 text-amber-700 border border-amber-200 font-medium">
                            <Moon className="w-3 h-3" />
                            <span>{st.is_drowsy ? 'Drowsiness Detected' : st.fatigue_status.replace(/_/g, ' ')}</span>
                          </span>
                        )}
                      </div>
                    )}
                  </div>
                );
              })
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
