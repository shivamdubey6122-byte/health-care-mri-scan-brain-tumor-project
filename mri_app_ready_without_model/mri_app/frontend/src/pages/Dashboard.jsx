import React, { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { getUserData } from "../utils/storage";
import {
  Upload,
  Brain,
  TrendingUp,
  Clock,
  FileText,
  Users,
  Activity,
  ArrowRight,
} from "lucide-react";

export default function Dashboard() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [stats, setStats] = useState({
    totalScans: 0,
    tumorDetected: 0,
    noTumor: 0,
    recentScans: [],
  });

  useEffect(() => {
    // Load predictions from localStorage (user-specific)
    const userId = user?.id || user?.email;
    const predictions = getUserData("predictions", userId, []);
    const totalScans = predictions.length;
    const tumorDetected = predictions.filter((p) => p.prediction?.label === "tumor").length;
    const noTumor = totalScans - tumorDetected;
    const recentScans = predictions.slice(-5).reverse();

    setStats({
      totalScans,
      tumorDetected,
      noTumor,
      recentScans,
    });
  }, [user]);

  const statCards = [
    {
      icon: Brain,
      label: "Total Scans",
      value: stats.totalScans,
      color: "#1c82ad",
      bg: "#e6f3ff",
    },
    {
      icon: Activity,
      label: "Tumor Detected",
      value: stats.tumorDetected,
      color: "#dc2626",
      bg: "#fee2e2",
    },
    {
      icon: TrendingUp,
      label: "No Tumor",
      value: stats.noTumor,
      color: "#16a34a",
      bg: "#dcfce7",
    },
    {
      icon: Clock,
      label: "Recent Scans",
      value: stats.recentScans.length,
      color: "#f59e0b",
      bg: "#fef3c7",
    },
  ];

  return (
    <div className="dashboard">
      <motion.div
        className="dashboard-header"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div>
          <h1>Welcome back, {user?.name || "User"}!</h1>
          <p>Here's your health overview</p>
        </div>
        <motion.button
          className="quick-scan-btn"
          onClick={() => navigate("/dashboard/upload")}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <Upload size={20} />
          New Scan
        </motion.button>
      </motion.div>

      {/* Stats Grid */}
      <div className="stats-grid">
        {statCards.map((stat, index) => {
          const Icon = stat.icon;
          return (
            <motion.div
              key={index}
              className="stat-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              whileHover={{ scale: 1.02, y: -5 }}
              style={{ "--stat-color": stat.color, "--stat-bg": stat.bg }}
            >
              <div className="stat-icon" style={{ background: stat.bg, color: stat.color }}>
                <Icon size={24} />
              </div>
              <div className="stat-content">
                <div className="stat-value">{stat.value}</div>
                <div className="stat-label">{stat.label}</div>
              </div>
            </motion.div>
          );
        })}
      </div>

      {/* Quick Actions */}
      <motion.div
        className="quick-actions"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
      >
        <h2>Quick Actions</h2>
        <div className="actions-grid">
          <motion.div
            className="action-card"
            onClick={() => navigate("/dashboard/upload")}
            whileHover={{ scale: 1.05, y: -5 }}
            whileTap={{ scale: 0.95 }}
          >
            <Upload size={32} />
            <h3>Upload Scan</h3>
            <p>Analyze a new brain MRI</p>
          </motion.div>
          <motion.div
            className="action-card"
            onClick={() => navigate("/dashboard/history")}
            whileHover={{ scale: 1.05, y: -5 }}
            whileTap={{ scale: 0.95 }}
          >
            <FileText size={32} />
            <h3>View History</h3>
            <p>Check past scan results</p>
          </motion.div>
          <motion.div
            className="action-card"
            onClick={() => navigate("/dashboard/doctors")}
            whileHover={{ scale: 1.05, y: -5 }}
            whileTap={{ scale: 0.95 }}
          >
            <Users size={32} />
            <h3>Find Doctors</h3>
            <p>Connect with specialists</p>
          </motion.div>
          <motion.div
            className="action-card"
            onClick={() => navigate("/dashboard/patients")}
            whileHover={{ scale: 1.05, y: -5 }}
            whileTap={{ scale: 0.95 }}
          >
            <Activity size={32} />
            <h3>Patient Records</h3>
            <p>Manage patient data</p>
          </motion.div>
        </div>
      </motion.div>

      {/* Recent Scans */}
      {stats.recentScans.length > 0 && (
        <motion.div
          className="recent-scans"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          <div className="section-header">
            <h2>Recent Scans</h2>
            <button onClick={() => navigate("/dashboard/history")}>
              View All <ArrowRight size={16} />
            </button>
          </div>
          <div className="scans-list">
            {stats.recentScans.map((scan, index) => (
              <motion.div
                key={index}
                className="scan-item"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.6 + index * 0.1 }}
                whileHover={{ scale: 1.02, x: 5 }}
              >
                <div className="scan-info">
                  <div className="scan-status">
                    <div
                      className={`status-badge ${
                        scan.prediction?.label === "tumor" ? "badge-tumor" : "badge-no-tumor"
                      }`}
                    >
                      {scan.prediction?.label === "tumor" ? "🔴 Tumor" : "🟢 No Tumor"}
                    </div>
                    <span className="scan-date">
                      {new Date(scan.timestamp || Date.now()).toLocaleDateString()}
                    </span>
                  </div>
                  <div className="scan-confidence">
                    Confidence: {(scan.prediction?.confidence * 100 || 0).toFixed(1)}%
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>
      )}
    </div>
  );
}

