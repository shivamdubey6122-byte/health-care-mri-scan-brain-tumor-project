import React, { useState } from "react";
import { motion } from "framer-motion";
import { useAuth } from "../context/AuthContext";
import { User, Mail, Phone, Calendar, Save, Edit } from "lucide-react";

export default function Profile() {
  const { user } = useAuth();
  const [editing, setEditing] = useState(false);
  const [formData, setFormData] = useState({
    name: user?.name || "",
    email: user?.email || "",
    phone: user?.phone || "",
    role: user?.role || "Patient",
    dateOfBirth: user?.dateOfBirth || "",
    address: user?.address || "",
  });

  const handleSave = () => {
    // Update user data
    const updatedUser = { ...user, ...formData };
    localStorage.setItem("user", JSON.stringify(updatedUser));
    setEditing(false);
    window.location.reload(); // Refresh to update context
  };

  return (
    <div className="profile-page">
      <motion.div
        className="profile-header"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1>
          <User size={32} />
          My Profile
        </h1>
        <p>Manage your personal information</p>
      </motion.div>

      <motion.div
        className="profile-card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
      >
        <div className="profile-avatar-section">
          <div className="profile-avatar-large">
            {formData.name?.charAt(0).toUpperCase() || "U"}
          </div>
          <h2>{formData.name || "User"}</h2>
          <p className="profile-role">{formData.role}</p>
        </div>

        <div className="profile-form">
          <div className="form-group">
            <label>
              <User size={18} />
              Full Name
            </label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              disabled={!editing}
            />
          </div>

          <div className="form-group">
            <label>
              <Mail size={18} />
              Email Address
            </label>
            <input
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              disabled={!editing}
            />
          </div>

          <div className="form-group">
            <label>
              <Phone size={18} />
              Phone Number
            </label>
            <input
              type="tel"
              value={formData.phone}
              onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
              disabled={!editing}
            />
          </div>

          <div className="form-group">
            <label>
              <Calendar size={18} />
              Date of Birth
            </label>
            <input
              type="date"
              value={formData.dateOfBirth}
              onChange={(e) => setFormData({ ...formData, dateOfBirth: e.target.value })}
              disabled={!editing}
            />
          </div>

          <div className="form-group">
            <label>Address</label>
            <textarea
              value={formData.address}
              onChange={(e) => setFormData({ ...formData, address: e.target.value })}
              disabled={!editing}
              rows={3}
            />
          </div>

          <div className="profile-actions">
            {editing ? (
              <>
                <motion.button
                  className="cancel-btn"
                  onClick={() => {
                    setFormData({
                      name: user?.name || "",
                      email: user?.email || "",
                      phone: user?.phone || "",
                      role: user?.role || "Patient",
                      dateOfBirth: user?.dateOfBirth || "",
                      address: user?.address || "",
                    });
                    setEditing(false);
                  }}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  Cancel
                </motion.button>
                <motion.button
                  className="save-btn"
                  onClick={handleSave}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  <Save size={18} />
                  Save Changes
                </motion.button>
              </>
            ) : (
              <motion.button
                className="edit-btn"
                onClick={() => setEditing(true)}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Edit size={18} />
                Edit Profile
              </motion.button>
            )}
          </div>
        </div>
      </motion.div>
    </div>
  );
}

