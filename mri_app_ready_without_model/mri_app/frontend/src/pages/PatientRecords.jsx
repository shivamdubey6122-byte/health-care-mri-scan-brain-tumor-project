import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useAuth } from "../context/AuthContext";
import { getUserData, setUserData } from "../utils/storage";
import {
  Users,
  Mail,
  Phone,
  Calendar,
  Plus,
  Search,
  Edit,
  Trash2,
  FileText,
} from "lucide-react";

export default function PatientRecords() {
  const { user } = useAuth();
  const [patients, setPatients] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [editingPatient, setEditingPatient] = useState(null);
  const [formData, setFormData] = useState({
    name: "",
    age: "",
    gender: "",
    email: "",
    phone: "",
    address: "",
    medicalHistory: "",
    bloodGroup: "",
  });

  useEffect(() => {
    loadPatients();
  }, [user]);

  const loadPatients = () => {
    const userId = user?.id || user?.email;
    const saved = getUserData("patients", userId, []);
    setPatients(saved);
  };

  const savePatients = (newPatients) => {
    const userId = user?.id || user?.email;
    setPatients(newPatients);
    setUserData("patients", userId, newPatients);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (editingPatient) {
      const updated = patients.map((p) =>
        p.id === editingPatient.id ? { ...editingPatient, ...formData } : p
      );
      savePatients(updated);
    } else {
      const newPatient = {
        id: Date.now(),
        ...formData,
        createdAt: new Date().toISOString(),
      };
      savePatients([...patients, newPatient]);
    }
    setShowModal(false);
    setEditingPatient(null);
    resetForm();
  };

  const resetForm = () => {
    setFormData({
      name: "",
      age: "",
      gender: "",
      email: "",
      phone: "",
      address: "",
      medicalHistory: "",
      bloodGroup: "",
    });
  };

  const handleEdit = (patient) => {
    setEditingPatient(patient);
    setFormData(patient);
    setShowModal(true);
  };

  const handleDelete = (id) => {
    if (window.confirm("Are you sure you want to delete this patient record?")) {
      savePatients(patients.filter((p) => p.id !== id));
    }
  };

  const filteredPatients = patients.filter(
    (patient) =>
      patient.name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      patient.email?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      patient.phone?.includes(searchTerm)
  );

  return (
    <div className="records-page">
      <div className="page-header">
        <div>
          <h1>
            <Users size={32} />
            Patient Records
          </h1>
          <p>Manage patient information and medical records</p>
        </div>
        <motion.button
          className="add-button"
          onClick={() => {
            setEditingPatient(null);
            resetForm();
            setShowModal(true);
          }}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <Plus size={20} />
          Add Patient
        </motion.button>
      </div>

      <div className="search-bar">
        <Search size={20} />
        <input
          type="text"
          placeholder="Search patients by name, email, or phone..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      <div className="records-grid">
        <AnimatePresence>
          {filteredPatients.map((patient, index) => (
            <motion.div
              key={patient.id}
              className="record-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.8 }}
              transition={{ delay: index * 0.05 }}
              whileHover={{ scale: 1.02, y: -5 }}
            >
              <div className="record-header">
                <div className="record-avatar">
                  {patient.name?.charAt(0) || "P"}
                </div>
                <div className="record-title">
                  <h3>{patient.name || "Unknown"}</h3>
                  <p className="record-subtitle">
                    {patient.age && `${patient.age} years`} {patient.gender && `• ${patient.gender}`}
                  </p>
                </div>
                <div className="record-actions">
                  <button onClick={() => handleEdit(patient)}>
                    <Edit size={18} />
                  </button>
                  <button onClick={() => handleDelete(patient.id)}>
                    <Trash2 size={18} />
                  </button>
                </div>
              </div>
              <div className="record-details">
                {patient.email && (
                  <div className="detail-item">
                    <Mail size={16} />
                    <span>{patient.email}</span>
                  </div>
                )}
                {patient.phone && (
                  <div className="detail-item">
                    <Phone size={16} />
                    <span>{patient.phone}</span>
                  </div>
                )}
                {patient.bloodGroup && (
                  <div className="detail-item">
                    <span className="detail-label">Blood Group:</span>
                    <span>{patient.bloodGroup}</span>
                  </div>
                )}
                {patient.medicalHistory && (
                  <div className="detail-item">
                    <FileText size={16} />
                    <span className="medical-history">{patient.medicalHistory}</span>
                  </div>
                )}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {filteredPatients.length === 0 && (
        <motion.div
          className="empty-state"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          <Users size={64} />
          <h3>No patients found</h3>
          <p>Add a new patient record to get started</p>
        </motion.div>
      )}

      {/* Modal */}
      <AnimatePresence>
        {showModal && (
          <motion.div
            className="modal-overlay"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setShowModal(false)}
          >
            <motion.div
              className="modal-content"
              initial={{ scale: 0.8, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.8, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
            >
              <h2>{editingPatient ? "Edit Patient" : "Add New Patient"}</h2>
              <form onSubmit={handleSubmit}>
                <div className="form-row">
                  <div className="form-group">
                    <label>Full Name</label>
                    <input
                      type="text"
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label>Age</label>
                    <input
                      type="number"
                      value={formData.age}
                      onChange={(e) => setFormData({ ...formData, age: e.target.value })}
                    />
                  </div>
                </div>
                <div className="form-row">
                  <div className="form-group">
                    <label>Gender</label>
                    <select
                      value={formData.gender}
                      onChange={(e) => setFormData({ ...formData, gender: e.target.value })}
                    >
                      <option value="">Select</option>
                      <option value="Male">Male</option>
                      <option value="Female">Female</option>
                      <option value="Other">Other</option>
                    </select>
                  </div>
                  <div className="form-group">
                    <label>Blood Group</label>
                    <select
                      value={formData.bloodGroup}
                      onChange={(e) => setFormData({ ...formData, bloodGroup: e.target.value })}
                    >
                      <option value="">Select</option>
                      <option value="A+">A+</option>
                      <option value="A-">A-</option>
                      <option value="B+">B+</option>
                      <option value="B-">B-</option>
                      <option value="AB+">AB+</option>
                      <option value="AB-">AB-</option>
                      <option value="O+">O+</option>
                      <option value="O-">O-</option>
                    </select>
                  </div>
                </div>
                <div className="form-group">
                  <label>Email</label>
                  <input
                    type="email"
                    value={formData.email}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  />
                </div>
                <div className="form-group">
                  <label>Phone</label>
                  <input
                    type="tel"
                    value={formData.phone}
                    onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                  />
                </div>
                <div className="form-group">
                  <label>Address</label>
                  <textarea
                    value={formData.address}
                    onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                    rows={2}
                  />
                </div>
                <div className="form-group">
                  <label>Medical History</label>
                  <textarea
                    value={formData.medicalHistory}
                    onChange={(e) =>
                      setFormData({ ...formData, medicalHistory: e.target.value })
                    }
                    rows={3}
                    placeholder="Previous conditions, medications, allergies..."
                  />
                </div>
                <div className="modal-actions">
                  <button type="button" onClick={() => setShowModal(false)}>
                    Cancel
                  </button>
                  <button type="submit">Save</button>
                </div>
              </form>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

