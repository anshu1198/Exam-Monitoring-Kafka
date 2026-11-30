import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { Classroom, Student } from '../types';
import { School, Plus, Users, Edit3, Trash2, X, Check } from 'lucide-react';

export const Classrooms: React.FC = () => {
  const [classrooms, setClassrooms] = useState<Classroom[]>([]);
  const [allStudents, setAllStudents] = useState<Student[]>([]);
  
  // Modals state
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [activeClassroom, setActiveClassroom] = useState<Classroom | null>(null);

  // Form fields
  const [name, setName] = useState('');
  const [code, setCode] = useState('');
  const [section, setSection] = useState('A');
  const [roomNumber, setRoomNumber] = useState('101');
  const [description, setDescription] = useState('');

  // Selected students to assign
  const [selectedStudentIds, setSelectedStudentIds] = useState<number[]>([]);

  const loadData = async () => {
    try {
      const [classRes, studRes] = await Promise.all([
        api.getClassrooms(),
        api.getStudents()
      ]);
      setClassrooms(classRes.data);
      setAllStudents(studRes.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const openCreateModal = () => {
    setName('');
    setCode('');
    setSection('A');
    setRoomNumber('101');
    setDescription('');
    setShowCreateModal(true);
  };

  const openEditModal = (c: Classroom) => {
    setActiveClassroom(c);
    setName(c.name);
    setCode(c.code);
    setSection(c.section || 'A');
    setRoomNumber(c.room_number || '');
    setDescription(c.description || '');
    setShowEditModal(true);
  };

  const handleCreateClassroom = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.createClassroom({
        name,
        code,
        section,
        room_number: roomNumber,
        description
      });
      setShowCreateModal(false);
      loadData();
    } catch (err: any) {
      alert('Error creating classroom: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleUpdateClassroom = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeClassroom) return;
    try {
      await api.updateClassroom(activeClassroom.id, {
        name,
        code,
        section,
        room_number: roomNumber,
        description
      });
      setShowEditModal(false);
      setActiveClassroom(null);
      loadData();
    } catch (err: any) {
      alert('Error updating classroom: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleDeleteClassroom = async (c: Classroom) => {
    if (!window.confirm(`Are you sure you want to delete classroom "${c.name}" (${c.code})?`)) {
      return;
    }
    try {
      await api.deleteClassroom(c.id);
      loadData();
    } catch (err: any) {
      alert('Error deleting classroom: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleAssignStudents = async () => {
    if (!activeClassroom) return;
    try {
      await api.assignStudents(activeClassroom.id, selectedStudentIds);
      setShowAssignModal(false);
      loadData();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
            <School className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-slate-800">Classroom Management</h2>
            <p className="text-[11px] text-slate-500">Configure lecture halls, sections, assign student rosters, and manage classrooms</p>
          </div>
        </div>

        <button
          onClick={openCreateModal}
          className="flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold shadow-sm transition"
        >
          <Plus className="w-4 h-4" />
          <span>Create Classroom</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {classrooms.map((c) => (
          <div key={c.id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4 hover:shadow-md transition flex flex-col justify-between">
            <div className="space-y-3">
              <div className="flex items-start justify-between">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-blue-50 text-blue-700 font-bold">{c.code}</span>
                    <span className="text-[10px] px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-semibold">Section {c.section || 'A'}</span>
                  </div>
                  <h3 className="text-sm font-bold text-slate-900 mt-1.5">{c.name}</h3>
                  <p className="text-xs text-slate-500 mt-0.5">Room {c.room_number || '-'}</p>
                </div>
                <div className="flex items-center gap-1">
                  <button
                    onClick={() => openEditModal(c)}
                    title="Edit Classroom"
                    className="p-1.5 text-slate-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition"
                  >
                    <Edit3 className="w-3.5 h-3.5" />
                  </button>
                  <button
                    onClick={() => handleDeleteClassroom(c)}
                    title="Delete Classroom"
                    className="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>

              <p className="text-xs text-slate-600 leading-relaxed line-clamp-2">
                {c.description || 'General classroom lecture hall configured for automated video observation.'}
              </p>
            </div>

            <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
              <span className="font-semibold text-slate-700">{c.student_count} Enrolled</span>
              <button
                onClick={() => {
                  setActiveClassroom(c);
                  setShowAssignModal(true);
                }}
                className="px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium text-[11px] flex items-center gap-1.5 transition"
              >
                <Users className="w-3.5 h-3.5" />
                <span>Assign Roster</span>
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Create Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-100">
              <h3 className="text-sm font-bold text-slate-800">Create New Classroom</h3>
              <button onClick={() => setShowCreateModal(false)}><X className="w-4 h-4 text-slate-400" /></button>
            </div>

            <form onSubmit={handleCreateClassroom} className="space-y-3.5 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Classroom Name *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. B.Tech Computer Science Hall"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 outline-none text-slate-800"
                />
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Room Code *</label>
                  <input
                    type="text"
                    required
                    placeholder="CS-402"
                    value={code}
                    onChange={(e) => setCode(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 outline-none text-slate-800 uppercase font-mono"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Section *</label>
                  <input
                    type="text"
                    required
                    placeholder="A, B, C"
                    value={section}
                    onChange={(e) => setSection(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 outline-none text-slate-800 uppercase"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Room No.</label>
                  <input
                    type="text"
                    placeholder="402"
                    value={roomNumber}
                    onChange={(e) => setRoomNumber(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 outline-none text-slate-800"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Description</label>
                <textarea
                  rows={2}
                  placeholder="Brief hall or lecture details"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 outline-none text-slate-800"
                />
              </div>

              <div className="pt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-semibold shadow-sm"
                >
                  Save Classroom
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Edit Classroom Modal */}
      {showEditModal && activeClassroom && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-100">
              <h3 className="text-sm font-bold text-slate-800">Edit Classroom</h3>
              <button onClick={() => setShowEditModal(false)}><X className="w-4 h-4 text-slate-400" /></button>
            </div>

            <form onSubmit={handleUpdateClassroom} className="space-y-3.5 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">Classroom Name *</label>
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 outline-none text-slate-800"
                />
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Room Code *</label>
                  <input
                    type="text"
                    required
                    value={code}
                    onChange={(e) => setCode(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 outline-none text-slate-800 uppercase font-mono"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Section *</label>
                  <input
                    type="text"
                    required
                    value={section}
                    onChange={(e) => setSection(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 outline-none text-slate-800 uppercase"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Room No.</label>
                  <input
                    type="text"
                    value={roomNumber}
                    onChange={(e) => setRoomNumber(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 outline-none text-slate-800"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Description</label>
                <textarea
                  rows={2}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 outline-none text-slate-800"
                />
              </div>

              <div className="pt-2 flex justify-end gap-2">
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
                  Update Classroom
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Assign Students Modal */}
      {showAssignModal && activeClassroom && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-100">
              <div>
                <h3 className="text-sm font-bold text-slate-800">Assign Students to Classroom</h3>
                <p className="text-xs text-slate-500">{activeClassroom.name} ({activeClassroom.code} - Section {activeClassroom.section || 'A'})</p>
              </div>
              <button onClick={() => setShowAssignModal(false)}><X className="w-4 h-4 text-slate-400" /></button>
            </div>

            <div className="max-h-60 overflow-y-auto space-y-1.5 divide-y divide-slate-100 text-xs">
              {allStudents.map((s) => {
                const isSelected = selectedStudentIds.includes(s.id);
                return (
                  <div
                    key={s.id}
                    onClick={() => {
                      if (isSelected) {
                        setSelectedStudentIds(selectedStudentIds.filter(id => id !== s.id));
                      } else {
                        setSelectedStudentIds([...selectedStudentIds, s.id]);
                      }
                    }}
                    className={`p-2.5 rounded-lg flex items-center justify-between cursor-pointer transition ${
                      isSelected ? 'bg-blue-50 border border-blue-200 text-blue-900' : 'hover:bg-slate-50 text-slate-800'
                    }`}
                  >
                    <div>
                      <p className="font-semibold">{s.name} (Roll: {s.roll_number})</p>
                      <p className="text-[10px] text-slate-500">{s.class_name || 'Class'} • Sec {s.section || 'A'} • Biometrics: {s.face_enrolled ? 'Enrolled' : 'Not Enrolled'}</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={isSelected}
                      readOnly
                      className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                    />
                  </div>
                );
              })}
            </div>

            <div className="pt-2 flex justify-between items-center border-t border-slate-100">
              <span className="text-xs text-slate-500">{selectedStudentIds.length} students selected</span>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => setShowAssignModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-100 text-slate-700 text-xs font-medium"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={handleAssignStudents}
                  className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold shadow-sm"
                >
                  Confirm Roster
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
