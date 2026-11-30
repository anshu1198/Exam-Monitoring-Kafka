import React, { useState, useEffect, useRef } from 'react';
import { api } from '../services/api';
import { Student } from '../types';
import {
  Users,
  UserPlus,
  Camera,
  Trash2,
  Search,
  CheckCircle2,
  XCircle,
  ShieldAlert,
  Upload,
  RefreshCw,
  X,
  FileCheck,
  FileText,
  Edit3
} from 'lucide-react';

export const StudentManagement: React.FC = () => {
  const [students, setStudents] = useState<Student[]>([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  // Modals state
  const [showAddModal, setShowAddModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);
  const [showEnrolModal, setShowEnrolModal] = useState(false);
  const [selectedStudent, setSelectedStudent] = useState<Student | null>(null);
  const [editingStudent, setEditingStudent] = useState<Student | null>(null);

  // New Student Form
  const [rollNumber, setRollNumber] = useState('');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [className, setClassName] = useState('B.Tech CSE');
  const [section, setSection] = useState('A');
  const [consentGiven, setConsentGiven] = useState(true);

  // Face Enrolment Form
  const [enrolFile, setEnrolFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [enrolling, setEnrolling] = useState(false);
  const [enrolMsg, setEnrolMsg] = useState<{ type: 'success' | 'error', text: string } | null>(null);

  // Live webcam capture state inside modal
  const [useWebcam, setUseWebcam] = useState(false);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const loadStudents = async () => {
    try {
      setLoading(true);
      const res = await api.getStudents({ search: search || undefined });
      setStudents(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadStudents();
  }, [search]);

  // Handle webcam stream inside modal
  useEffect(() => {
    let stream: MediaStream | null = null;
    if (useWebcam && videoRef.current) {
      navigator.mediaDevices.getUserMedia({ video: true })
        .then((s) => {
          stream = s;
          if (videoRef.current) {
            videoRef.current.srcObject = s;
            videoRef.current.play();
          }
        })
        .catch((err) => {
          console.error("Camera access error:", err);
          alert("Could not access camera for face capture.");
          setUseWebcam(false);
        });
    }

    return () => {
      if (stream) {
        stream.getTracks().forEach((track) => track.stop());
      }
    };
  }, [useWebcam]);

  const handleCaptureWebcam = () => {
    if (videoRef.current && canvasRef.current) {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      canvas.width = video.videoWidth || 640;
      canvas.height = video.videoHeight || 480;
      const ctx = canvas.getContext('2d');
      if (ctx) {
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        canvas.toBlob((blob) => {
          if (blob) {
            const file = new File([blob], `webcam_face_${Date.now()}.jpg`, { type: 'image/jpeg' });
            setEnrolFile(file);
            setPreviewUrl(URL.createObjectURL(blob));
            setUseWebcam(false);
          }
        }, 'image/jpeg');
      }
    }
  };

  const handleAddStudent = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.createStudent({
        roll_number: rollNumber,
        name,
        email: email || undefined,
        class_name: className,
        section,
        consent_given: consentGiven
      });
      setShowAddModal(false);
      setRollNumber('');
      setName('');
      setEmail('');
      loadStudents();
    } catch (err: any) {
      alert('Error creating student: ' + (err.response?.data?.detail || err.message));
    }
  };

  const openEditModal = (st: Student) => {
    setEditingStudent(st);
    setRollNumber(st.roll_number);
    setName(st.name);
    setEmail(st.email || '');
    setClassName(st.class_name || 'B.Tech CSE');
    setSection(st.section || 'A');
    setShowEditModal(true);
  };

  const handleUpdateStudent = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingStudent) return;
    try {
      await api.updateStudent(editingStudent.id, {
        roll_number: rollNumber,
        name,
        email: email || undefined,
        class_name: className,
        section
      });
      setShowEditModal(false);
      setEditingStudent(null);
      loadStudents();
    } catch (err: any) {
      alert('Error updating student: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleEnrolFace = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedStudent || !enrolFile) return;

    setEnrolling(true);
    setEnrolMsg(null);
    try {
      const formData = new FormData();
      formData.append('file', enrolFile);
      const res = await api.enrolFace(selectedStudent.id, formData);
      setEnrolMsg({ type: 'success', text: res.data.message });
      loadStudents();
      setTimeout(() => {
        setShowEnrolModal(false);
        setEnrolFile(null);
        setPreviewUrl(null);
        setEnrolMsg(null);
      }, 1500);
    } catch (err: any) {
      setEnrolMsg({ type: 'error', text: err.response?.data?.detail || 'Failed to enroll face.' });
    } finally {
      setEnrolling(false);
    }
  };

  const handleDeleteBiometrics = async (studentId: number) => {
    if (confirm("Delete biometric facial embeddings for this student? Biometric data will be permanently purged.")) {
      try {
        await api.deleteBiometrics(studentId);
        loadStudents();
      } catch (err) {
        console.error(err);
      }
    }
  };

  const handleDeleteStudent = async (studentId: number) => {
    if (confirm("Are you sure you want to delete this student record?")) {
      try {
        await api.deleteStudent(studentId);
        loadStudents();
      } catch (err) {
        console.error(err);
      }
    }
  };

  const handleDownloadStudentReport = async (studentId: number, rollNumber: string) => {
    try {
      await api.downloadBlob(`/reports/student/${studentId}/pdf`, `student_cumulative_report_${rollNumber || studentId}.pdf`);
    } catch (err) {
      console.error('Download failed, using direct fallback:', err);
      window.open(api.getCumulativeStudentPdfUrl(studentId), '_blank');
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
            <Users className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-slate-800">Student Biometric & Profile Management</h2>
            <p className="text-[11px] text-slate-500">Teacher-controlled registration, face enrolment & consent management</p>
          </div>
        </div>

        <button
          onClick={() => setShowAddModal(true)}
          className="flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold shadow-sm transition"
        >
          <UserPlus className="w-4 h-4" />
          <span>Register New Student</span>
        </button>
      </div>

      {/* Search and Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="p-4 border-b border-slate-100 flex items-center justify-between gap-4">
          <div className="relative max-w-sm w-full">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search by student name or roll number..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full text-xs pl-9 pr-4 py-2 bg-slate-50 border border-slate-200 rounded-lg outline-none focus:border-blue-500 text-slate-800"
            />
          </div>
          <span className="text-xs text-slate-500 font-medium">Total: <b>{students.length}</b> Students</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-500 border-b border-slate-200 font-medium">
              <tr>
                <th className="px-5 py-3">Student Name</th>
                <th className="px-5 py-3">Roll Number</th>
                <th className="px-5 py-3">Class & Section</th>
                <th className="px-5 py-3">Biometric Consent</th>
                <th className="px-5 py-3">Face Enrolled</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {students.length === 0 ? (
                <tr>
                  <td colSpan={6} className="text-center py-8 text-slate-400">
                    No students registered yet. Click 'Register New Student' above.
                  </td>
                </tr>
              ) : (
                students.map((st) => (
                  <tr key={st.id} className="hover:bg-slate-50/60 transition">
                    <td className="px-5 py-3 font-semibold text-slate-900 flex items-center gap-2.5">
                      <div className="w-7 h-7 rounded-full bg-slate-100 border border-slate-200 flex items-center justify-center font-bold text-[10px] text-slate-700">
                        {st.name[0]}
                      </div>
                      <span>{st.name}</span>
                    </td>
                    <td className="px-5 py-3 font-mono font-medium">{st.roll_number}</td>
                    <td className="px-5 py-3">{st.class_name} - {st.section}</td>
                    <td className="px-5 py-3">
                      {st.consent_given ? (
                        <span className="inline-flex items-center gap-1 text-[11px] text-emerald-600 font-medium">
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          <span>Consent Granted</span>
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[11px] text-red-500 font-medium">
                          <XCircle className="w-3.5 h-3.5" />
                          <span>No Consent</span>
                        </span>
                      )}
                    </td>
                    <td className="px-5 py-3">
                      {st.face_enrolled ? (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                          <CheckCircle2 className="w-3 h-3" />
                          <span>Enrolled</span>
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-semibold bg-slate-100 text-slate-600">
                          <span>Not Enrolled</span>
                        </span>
                      )}
                    </td>
                    <td className="px-5 py-3 text-right space-x-2">
                      <button
                        onClick={() => handleDownloadStudentReport(st.id, st.roll_number)}
                        title="Download Activity Summary Report"
                        className="px-2.5 py-1 rounded bg-indigo-50 text-indigo-700 hover:bg-indigo-100 font-medium text-[11px] transition inline-flex items-center gap-1"
                      >
                        <FileText className="w-3 h-3" />
                        <span>Report</span>
                      </button>

                      <button
                        onClick={() => {
                          setSelectedStudent(st);
                          setShowEnrolModal(true);
                          setPreviewUrl(null);
                          setEnrolFile(null);
                        }}
                        className="px-2.5 py-1 rounded bg-blue-50 text-blue-600 hover:bg-blue-100 font-medium text-[11px] transition"
                      >
                        {st.face_enrolled ? 'Re-Enrol Face' : 'Enrol Face'}
                      </button>

                      {st.face_enrolled && (
                        <button
                          onClick={() => handleDeleteBiometrics(st.id)}
                          title="Purge Biometrics"
                          className="px-2 py-1 rounded bg-amber-50 text-amber-700 hover:bg-amber-100 font-medium text-[11px] transition"
                        >
                          Purge Biometrics
                        </button>
                      )}

                      <button
                        onClick={() => openEditModal(st)}
                        title="Edit Student Profile & Section"
                        className="p-1 text-slate-400 hover:text-blue-600 transition"
                      >
                        <Edit3 className="w-3.5 h-3.5" />
                      </button>

                      <button
                        onClick={() => handleDeleteStudent(st.id)}
                        title="Delete Student"
                        className="p-1 text-slate-400 hover:text-red-500 transition"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Student Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-100">
              <h3 className="text-sm font-bold text-slate-800">Register New Student</h3>
              <button onClick={() => setShowAddModal(false)} className="text-slate-400 hover:text-slate-600">
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleAddStudent} className="space-y-3.5 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Roll Number *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. 21"
                  value={rollNumber}
                  onChange={(e) => setRollNumber(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-800 outline-none font-mono"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Full Name *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Rahul Sharma"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-800 outline-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Class</label>
                  <input
                    type="text"
                    value={className}
                    onChange={(e) => setClassName(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-800 outline-none"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Section</label>
                  <input
                    type="text"
                    value={section}
                    onChange={(e) => setSection(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-800 outline-none uppercase"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Email Address (Optional)</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-800 outline-none"
                />
              </div>

              <div className="flex items-center gap-2 pt-1">
                <input
                  type="checkbox"
                  id="consent"
                  checked={consentGiven}
                  onChange={(e) => setConsentGiven(e.target.checked)}
                  className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                />
                <label htmlFor="consent" className="text-slate-600 font-medium">
                  Student has signed informed biometric face observation consent.
                </label>
              </div>

              <div className="pt-3 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-semibold shadow-sm"
                >
                  Save Student
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Edit Student Modal */}
      {showEditModal && editingStudent && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-100">
              <h3 className="text-sm font-bold text-slate-800">Edit Student Profile & Section</h3>
              <button onClick={() => setShowEditModal(false)} className="text-slate-400 hover:text-slate-600">
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleUpdateStudent} className="space-y-3.5 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Roll Number *</label>
                <input
                  type="text"
                  required
                  value={rollNumber}
                  onChange={(e) => setRollNumber(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-800 outline-none font-mono"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Full Name *</label>
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-800 outline-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Class</label>
                  <input
                    type="text"
                    value={className}
                    onChange={(e) => setClassName(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-800 outline-none"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Section</label>
                  <input
                    type="text"
                    value={section}
                    onChange={(e) => setSection(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-800 outline-none uppercase"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Email Address</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-800 outline-none"
                />
              </div>

              <div className="pt-3 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowEditModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-semibold shadow-sm"
                >
                  Update Student
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Face Enrolment Modal */}
      {showEnrolModal && selectedStudent && (
        <div className="fixed inset-0 z-50 bg-black/60 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-100">
              <div>
                <h3 className="text-sm font-bold text-slate-800">Enrol Facial Biometrics</h3>
                <p className="text-[11px] text-slate-500">{selectedStudent.name} (Roll: {selectedStudent.roll_number})</p>
              </div>
              <button
                onClick={() => {
                  setShowEnrolModal(false);
                  setUseWebcam(false);
                }}
                className="text-slate-400 hover:text-slate-600"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {enrolMsg && (
              <div
                className={`p-3 rounded-lg text-xs flex items-center gap-2 ${
                  enrolMsg.type === 'success' ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-red-50 text-red-700 border border-red-200'
                }`}
              >
                {enrolMsg.type === 'success' ? <CheckCircle2 className="w-4 h-4" /> : <ShieldAlert className="w-4 h-4" />}
                <span>{enrolMsg.text}</span>
              </div>
            )}

            {/* Webcam / Upload Selection */}
            <div className="space-y-4">
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => setUseWebcam(false)}
                  className={`flex-1 py-2 text-xs font-semibold rounded-lg border transition ${
                    !useWebcam ? 'bg-blue-50 text-blue-700 border-blue-200' : 'bg-slate-50 text-slate-600 border-slate-200'
                  }`}
                >
                  Upload Photo
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setUseWebcam(true);
                    setPreviewUrl(null);
                    setEnrolFile(null);
                  }}
                  className={`flex-1 py-2 text-xs font-semibold rounded-lg border transition ${
                    useWebcam ? 'bg-blue-50 text-blue-700 border-blue-200' : 'bg-slate-50 text-slate-600 border-slate-200'
                  }`}
                >
                  Live Webcam Capture
                </button>
              </div>

              {useWebcam ? (
                <div className="space-y-2">
                  <div className="bg-slate-900 rounded-xl overflow-hidden aspect-video flex items-center justify-center relative">
                    <video ref={videoRef} className="w-full h-full object-cover" autoPlay playsInline muted />
                    <canvas ref={canvasRef} className="hidden" />
                  </div>
                  <button
                    type="button"
                    onClick={handleCaptureWebcam}
                    className="w-full py-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold shadow flex items-center justify-center gap-2"
                  >
                    <Camera className="w-4 h-4" />
                    <span>Snap Photograph</span>
                  </button>
                </div>
              ) : (
                <div>
                  <div className="border-2 border-dashed border-slate-300 rounded-xl p-6 text-center hover:bg-slate-50 transition cursor-pointer relative">
                    <input
                      type="file"
                      accept="image/*"
                      onChange={(e) => {
                        if (e.target.files && e.target.files[0]) {
                          const file = e.target.files[0];
                          setEnrolFile(file);
                          setPreviewUrl(URL.createObjectURL(file));
                        }
                      }}
                      className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                    />
                    {previewUrl ? (
                      <img src={previewUrl} alt="Preview" className="w-32 h-32 object-cover rounded-xl mx-auto shadow" />
                    ) : (
                      <div>
                        <Camera className="w-8 h-8 text-slate-400 mx-auto mb-2" />
                        <p className="text-xs font-semibold text-slate-700">Select clear frontal face photograph</p>
                        <p className="text-[11px] text-slate-400 mt-1">PNG, JPG, or WEBP under good lighting</p>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {previewUrl && (
                <div className="p-3 bg-blue-50/70 border border-blue-100 rounded-xl text-xs text-blue-900 flex items-start gap-2">
                  <FileCheck className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
                  <div>
                    <p className="font-semibold">Photo ready for deep feature extraction</p>
                    <p className="text-[11px] text-blue-700 mt-0.5">YuNet will detect landmarks and SFace will extract 128-D normalized biometric embeddings.</p>
                  </div>
                </div>
              )}
            </div>

            <div className="pt-2 flex justify-end gap-2 border-t border-slate-100">
              <button
                type="button"
                onClick={() => {
                  setShowEnrolModal(false);
                  setUseWebcam(false);
                }}
                className="px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium text-xs"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={enrolling || !enrolFile}
                onClick={handleEnrolFace}
                className="px-5 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs shadow-md transition disabled:opacity-50"
              >
                {enrolling ? 'Extracting Embeddings...' : 'Confirm Biometric Enrolment'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

