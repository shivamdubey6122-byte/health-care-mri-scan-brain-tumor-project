import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useAuth } from "../context/AuthContext";
import { getUserData, setUserData } from "../utils/storage";
import {
  UserCheck,
  Mail,
  Phone,
  MapPin,
  Plus,
  Search,
  Filter,
  Edit,
  Trash2,
} from "lucide-react";

export default function DoctorRecords() {
  const { user } = useAuth();
  const [doctors, setDoctors] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [editingDoctor, setEditingDoctor] = useState(null);
  const [formData, setFormData] = useState({
    name: "",
    specialization: "",
    email: "",
    phone: "",
    hospital: "",
    experience: "",
    qualifications: "",
  });

  useEffect(() => {
    loadDoctors();
  }, [user]);

  const loadDoctors = () => {
    const userId = user?.id || user?.email;
    const saved = getUserData("doctors", userId, null);
    if (saved && saved.length > 0) {
      setDoctors(saved);
    } else {
      // Sample data (only for new users)
      const sampleDoctors = [
        {
          id: 1,
          name: "Dr. Sarah Johnson",
          specialization: "Neurologist",
          email: "sarah.johnson@hospital.com",
          phone: "+1 (555) 123-4567",
          hospital: "City General Hospital",
          experience: "15 years",
          qualifications: "MD, PhD Neurology",
        },
        {
          id: 2,
          name: "Dr. Michael Chen",
          specialization: "Neurosurgeon",
          email: "michael.chen@hospital.com",
          phone: "+1 (555) 234-5678",
          hospital: "Regional Medical Center",
          experience: "12 years",
          qualifications: "MD, FACS",
        },
      ];
      setDoctors(sampleDoctors);
      setUserData("doctors", userId, sampleDoctors);
    }
  };

  const saveDoctors = (newDoctors) => {
    const userId = user?.id || user?.email;
    setDoctors(newDoctors);
    setUserData("doctors", userId, newDoctors);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (editingDoctor) {
      const updated = doctors.map((d) =>
        d.id === editingDoctor.id ? { ...editingDoctor, ...formData } : d
      );
      saveDoctors(updated);
    } else {
      const newDoctor = {
        id: Date.now(),
        ...formData,
      };
      saveDoctors([...doctors, newDoctor]);
    }
    setShowModal(false);
    setEditingDoctor(null);
    setFormData({
      name: "",
      specialization: "",
      email: "",
      phone: "",
      hospital: "",
      experience: "",
      qualifications: "",
    });
  };

  const handleEdit = (doctor) => {
    setEditingDoctor(doctor);
    setFormData(doctor);
    setShowModal(true);
  };

  const handleDelete = (id) => {
    if (window.confirm("Are you sure you want to delete this doctor?")) {
      saveDoctors(doctors.filter((d) => d.id !== id));
    }
  };

  const filteredDoctors = doctors.filter(
    (doctor) =>
      doctor.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      doctor.specialization.toLowerCase().includes(searchTerm.toLowerCase()) ||
      doctor.hospital.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="records-page">
      <div className="page-header">
        <div>
          <h1>
            <UserCheck size={32} />
            Doctor Records
          </h1>
          <p>Manage and view doctor information</p>
        </div>
        <motion.button
          className="add-button"
          onClick={() => {
            setEditingDoctor(null);
            setFormData({
              name: "",
              specialization: "",
              email: "",
              phone: "",
              hospital: "",
              experience: "",
              qualifications: "",
            });
            setShowModal(true);
          }}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <Plus size={20} />
          Add Doctor
        </motion.button>
      </div>

      <div className="search-bar">
        <Search size={20} />
        <input
          type="text"
          placeholder="Search doctors by name, specialization, or hospital..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      <div className="records-grid">
        <AnimatePresence>
          {filteredDoctors.map((doctor, index) => (
            <motion.div
              key={doctor.id}
              className="record-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.8 }}
              transition={{ delay: index * 0.05 }}
              whileHover={{ scale: 1.02, y: -5 }}
            >
              <div className="record-header">
                <div className="record-avatar">
                  {doctor.name.charAt(0)}
                </div>
                <div className="record-title">
                  <h3>{doctor.name}</h3>
                  <p className="record-subtitle">{doctor.specialization}</p>
                </div>
                <div className="record-actions">
                  <button onClick={() => handleEdit(doctor)}>
                    <Edit size={18} />
                  </button>
                  <button onClick={() => handleDelete(doctor.id)}>
                    <Trash2 size={18} />
                  </button>
                </div>
              </div>
              <div className="record-details">
                <div className="detail-item">
                  <Mail size={16} />
                  <span>{doctor.email}</span>
                </div>
                <div className="detail-item">
                  <Phone size={16} />
                  <span>{doctor.phone}</span>
                </div>
                <div className="detail-item">
                  <MapPin size={16} />
                  <span>{doctor.hospital}</span>
                </div>
                <div className="detail-item">
                  <span className="detail-label">Experience:</span>
                  <span>{doctor.experience}</span>
                </div>
                <div className="detail-item">
                  <span className="detail-label">Qualifications:</span>
                  <span>{doctor.qualifications}</span>
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {filteredDoctors.length === 0 && (
        <motion.div
          className="empty-state"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          <UserCheck size={64} />
          <h3>No doctors found</h3>
          <p>Add a new doctor to get started</p>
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
              <h2>{editingDoctor ? "Edit Doctor" : "Add New Doctor"}</h2>
              <form onSubmit={handleSubmit}>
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
                  <label>Specialization</label>
                  <input
                    type="text"
                    value={formData.specialization}
                    onChange={(e) =>
                      setFormData({ ...formData, specialization: e.target.value })
                    }
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Email</label>
                  <input
                    type="email"
                    value={formData.email}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Phone</label>
                  <input
                    type="tel"
                    value={formData.phone}
                    onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Hospital</label>
                  <input
                    type="text"
                    value={formData.hospital}
                    onChange={(e) => setFormData({ ...formData, hospital: e.target.value })}
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Experience</label>
                  <input
                    type="text"
                    value={formData.experience}
                    onChange={(e) =>
                      setFormData({ ...formData, experience: e.target.value })
                    }
                    placeholder="e.g., 10 years"
                  />
                </div>
                <div className="form-group">
                  <label>Qualifications</label>
                  <input
                    type="text"
                    value={formData.qualifications}
                    onChange={(e) =>
                      setFormData({ ...formData, qualifications: e.target.value })
                    }
                    placeholder="e.g., MD, PhD"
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

