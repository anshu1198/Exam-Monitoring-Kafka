import axios from 'axios';

// When running on Vite dev server (port 5173), direct requests to FastAPI port 8000.
// When accessed via FastAPI port 8000, use relative paths.
export const BACKEND_URL = (typeof window !== 'undefined' && window.location.port === '5173')
  ? `${window.location.protocol}//${window.location.hostname}:8000`
  : '';

export const API_BASE = `${BACKEND_URL}/api/v1`;

export const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const api = {
  // Auth
  login: (data: any) => apiClient.post('/auth/login-json', data),
  register: (data: any) => apiClient.post('/auth/register', data),
  getMe: () => apiClient.get('/auth/me'),

  // Students
  getStudents: (params?: any) => apiClient.get('/students/', { params }),
  getStudent: (id: number) => apiClient.get(`/students/${id}`),
  createStudent: (data: any) => apiClient.post('/students/', data),
  updateStudent: (id: number, data: any) => apiClient.put(`/students/${id}`, data),
  deleteStudent: (id: number) => apiClient.delete(`/students/${id}`),
  enrolFace: (id: number, formData: FormData) => apiClient.post(`/students/${id}/enrol-face`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  deleteBiometrics: (id: number) => apiClient.delete(`/students/${id}/biometrics`),

  // Classrooms
  getClassrooms: () => apiClient.get('/classrooms/'),
  createClassroom: (data: any) => apiClient.post('/classrooms/', data),
  updateClassroom: (id: number, data: any) => apiClient.put(`/classrooms/${id}`, data),
  deleteClassroom: (id: number) => apiClient.delete(`/classrooms/${id}`),
  getClassroomStudents: (id: number) => apiClient.get(`/classrooms/${id}/students`),
  assignStudents: (id: number, student_ids: number[]) => apiClient.post(`/classrooms/${id}/students`, { student_ids }),

  // Sessions
  getSessions: (params?: any) => apiClient.get('/sessions/', { params }),
  getSession: (id: number) => apiClient.get(`/sessions/${id}`),
  createSession: (data: any) => apiClient.post('/sessions/', data),
  completeSession: (id: number) => apiClient.post(`/sessions/${id}/complete`),
  deleteSession: (id: number) => apiClient.delete(`/sessions/${id}`),
  uploadVideo: (id: number, formData: FormData) => apiClient.post(`/sessions/${id}/upload-video`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  startProcessing: (id: number) => apiClient.post(`/sessions/${id}/start-processing`),
  getJobStatus: (id: number) => apiClient.get(`/sessions/${id}/job-status`),
  startLive: (id: number, cameraSource: string = '0') => apiClient.post(`/sessions/${id}/start-live?camera_source=${cameraSource}`),
  pauseLive: (id: number) => apiClient.post(`/sessions/${id}/pause-live`),
  stopLive: (id: number) => apiClient.post(`/sessions/${id}/stop-live`),
  getLiveState: (id: number) => apiClient.get(`/monitoring/live/${id}/state`),
  sendLiveFrame: (sessionId: number, formData: FormData) => apiClient.post(`/monitoring/live/${sessionId}/frame`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),

  // Dashboard & Reports
  getClassDashboard: (id: number) => apiClient.get(`/dashboard/session/${id}`),
  getStudentReport: (sessionId: number, studentId: number) => apiClient.get(`/dashboard/session/${sessionId}/student/${studentId}`),
  getSessionTracks: (id: number) => apiClient.get(`/dashboard/session/${id}/tracks`),
  getMyActivity: () => apiClient.get('/dashboard/my-activity'),

  // Settings
  getSettings: () => apiClient.get('/settings/'),
  saveSettings: (data: any) => apiClient.post('/settings/', data),

  // Apache Kafka & Streaming Engine
  getKafkaStatus: () => apiClient.get('/kafka/status'),
  getKafkaTopics: () => apiClient.get('/kafka/topics'),
  getKafkaMetrics: () => apiClient.get('/kafka/metrics'),
  getKafkaDeadLetters: () => apiClient.get('/kafka/dead-letters'),
  getKafkaAlerts: () => apiClient.get('/kafka/alerts'),

  // Reproducible Benchmarking Engine
  runBenchmark: (maxFrames: number = 35, iterations: number = 1) =>
    apiClient.post(`/benchmarks/run?max_frames=${maxFrames}&iterations=${iterations}`),
  getLatestBenchmark: () => apiClient.get('/benchmarks/latest'),
  getBenchmarkHistory: () => apiClient.get('/benchmarks/history'),
  getBenchmarkCsvUrl: (expId: string) => `${BACKEND_URL}/api/v1/benchmarks/export/${expId}/csv`,
  getBenchmarkJsonUrl: (expId: string) => `${BACKEND_URL}/api/v1/benchmarks/export/${expId}/json`,

  // Bias and Fairness Audit Engine
  runFairnessAudit: (maxFrames: number = 30) =>
    apiClient.post(`/fairness/audit?max_frames=${maxFrames}`),
  getLatestFairnessAudit: () => apiClient.get('/fairness/latest'),
  getFairnessReportUrl: (auditId: string) => `${BACKEND_URL}/api/v1/fairness/report/${auditId}`,

  // Dataset Integration
  getDatasetInfo: () => apiClient.get('/datasets/info'),
  getDatasetVideos: () => apiClient.get('/datasets/videos'),

  // Export URLs with embedded auth token
  getStudentPdfUrl: (sessionId: number, studentId: number) => {
    const token = localStorage.getItem('token') || '';
    return `${BACKEND_URL}/api/v1/reports/session/${sessionId}/student/${studentId}/pdf?token=${encodeURIComponent(token)}`;
  },
  getStudentExcelUrl: (sessionId: number, studentId: number) => {
    const token = localStorage.getItem('token') || '';
    return `${BACKEND_URL}/api/v1/reports/session/${sessionId}/student/${studentId}/excel?token=${encodeURIComponent(token)}`;
  },
  getStudentCsvUrl: (sessionId: number, studentId: number) => {
    const token = localStorage.getItem('token') || '';
    return `${BACKEND_URL}/api/v1/reports/session/${sessionId}/student/${studentId}/csv?token=${encodeURIComponent(token)}`;
  },
  getCumulativeStudentPdfUrl: (studentId: number) => {
    const token = localStorage.getItem('token') || '';
    return `${BACKEND_URL}/api/v1/reports/student/${studentId}/pdf?token=${encodeURIComponent(token)}`;
  },
  getClassPdfUrl: (sessionId: number) => {
    const token = localStorage.getItem('token') || '';
    return `${BACKEND_URL}/api/v1/reports/session/${sessionId}/class/pdf?token=${encodeURIComponent(token)}`;
  },
  getSessionExcelUrl: (sessionId: number) => {
    const token = localStorage.getItem('token') || '';
    return `${BACKEND_URL}/api/v1/reports/session/${sessionId}/excel?token=${encodeURIComponent(token)}`;
  },
  getSessionCsvUrl: (sessionId: number) => {
    const token = localStorage.getItem('token') || '';
    return `${BACKEND_URL}/api/v1/reports/session/${sessionId}/csv?token=${encodeURIComponent(token)}`;
  },

  // Authenticated direct blob download
  downloadBlob: async (endpoint: string, defaultFilename: string) => {
    const response = await apiClient.get(endpoint, {
      responseType: 'blob',
    });
    const blob = new Blob([response.data], {
      type: response.headers['content-type'] || 'application/octet-stream',
    });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = defaultFilename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  },
};

