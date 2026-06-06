import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { History as HistoryIcon, Calendar, Filter, Download, Eye } from "lucide-react";
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

export default function History() {
  const [predictions, setPredictions] = useState([]);
  const [filter, setFilter] = useState("all");
  const [selectedPrediction, setSelectedPrediction] = useState(null);

  useEffect(() => {
    loadPredictions();
  }, []);

  const loadPredictions = () => {
    const saved = localStorage.getItem("predictions");
    if (saved) {
      setPredictions(JSON.parse(saved));
    }
  };

  const filteredPredictions = predictions.filter((p) => {
    if (filter === "all") return true;
    return p.prediction?.label === filter;
  });

  const stats = {
    total: predictions.length,
    tumor: predictions.filter((p) => p.prediction?.label === "tumor").length,
    noTumor: predictions.filter((p) => p.prediction?.label === "no_tumor").length,
  };

  const chartData = [
    { name: "Tumor", value: stats.tumor, color: "#dc2626" },
    { name: "No Tumor", value: stats.noTumor, color: "#16a34a" },
  ];

  const exportData = () => {
    const dataStr = JSON.stringify(predictions, null, 2);
    const dataBlob = new Blob([dataStr], { type: "application/json" });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `brainscan-history-${new Date().toISOString()}.json`;
    link.click();
  };

  return (
    <div className="history-page">
      <div className="page-header">
        <div>
          <h1>
            <HistoryIcon size={32} />
            Scan History
          </h1>
          <p>View all your previous scan results</p>
        </div>
        {predictions.length > 0 && (
          <motion.button
            className="export-button"
            onClick={exportData}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Download size={20} />
            Export Data
          </motion.button>
        )}
      </div>

      {predictions.length > 0 && (
        <div className="history-stats">
          <motion.div
            className="stat-box"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <div className="stat-value">{stats.total}</div>
            <div className="stat-label">Total Scans</div>
          </motion.div>
          <motion.div
            className="stat-box"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
          >
            <div className="stat-value" style={{ color: "#dc2626" }}>
              {stats.tumor}
            </div>
            <div className="stat-label">Tumor Detected</div>
          </motion.div>
          <motion.div
            className="stat-box"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <div className="stat-value" style={{ color: "#16a34a" }}>
              {stats.noTumor}
            </div>
            <div className="stat-label">No Tumor</div>
          </motion.div>
        </div>
      )}

      {predictions.length > 0 && (
        <div className="history-chart">
          <h3>Distribution Overview</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value}`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {chartData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      )}

      <div className="filter-bar">
        <Filter size={20} />
        <button
          className={filter === "all" ? "active" : ""}
          onClick={() => setFilter("all")}
        >
          All
        </button>
        <button
          className={filter === "tumor" ? "active" : ""}
          onClick={() => setFilter("tumor")}
        >
          Tumor
        </button>
        <button
          className={filter === "no_tumor" ? "active" : ""}
          onClick={() => setFilter("no_tumor")}
        >
          No Tumor
        </button>
      </div>

      <div className="history-list">
        <AnimatePresence>
          {filteredPredictions.length === 0 ? (
            <motion.div
              className="empty-state"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
            >
              <HistoryIcon size={64} />
              <h3>No scans found</h3>
              <p>
                {filter === "all"
                  ? "Upload your first scan to get started"
                  : `No ${filter === "tumor" ? "tumor" : "no tumor"} scans found`}
              </p>
            </motion.div>
          ) : (
            filteredPredictions
              .sort((a, b) => (b.timestamp || 0) - (a.timestamp || 0))
              .map((prediction, index) => (
                <motion.div
                  key={prediction.id || index}
                  className="history-item"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  transition={{ delay: index * 0.05 }} 
                  whileHover={{ scale: 1.02, x: 5 }}
                >
                  <div className="history-item-header">
                    <div
                      className={`status-badge ${
                        prediction.prediction?.label === "tumor"
                          ? "badge-tumor"
                          : "badge-no-tumor"
                      }`}
                    >
                      {prediction.prediction?.label === "tumor"
                        ? "🔴 Tumor Detected"
                        : "🟢 No Tumor"}
                    </div>
                    <div className="history-date">
                      <Calendar size={16} />
                      {new Date(
                        prediction.timestamp || Date.now()
                      ).toLocaleString()}
                    </div>
                  </div>
                  <div className="history-item-body">
                    <div className="confidence-info">
                      <span>Confidence: </span>
                      <strong>
                        {(
                          (prediction.prediction?.confidence || 0) * 100
                        ).toFixed(2)}
                        %
                      </strong>
                    </div>
                    {prediction.filename && (
                      <div className="filename-info">
                        File: {prediction.filename}
                      </div>
                    )}
                  </div>
                  <button
                    className="view-details-btn"
                    onClick={() => setSelectedPrediction(prediction)}
                  >
                    <Eye size={16} />
                    View Details
                  </button>
                </motion.div>
              ))
          )}
        </AnimatePresence>
      </div>

      {/* Detail Modal */}
      <AnimatePresence>
        {selectedPrediction && (
          <motion.div
            className="modal-overlay"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setSelectedPrediction(null)}
          >
            <motion.div
              className="modal-content large"
              initial={{ scale: 0.8, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.8, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
            >
              <h2>Scan Details</h2>
              <div className="prediction-details">
                <div className="detail-section">
                  <h3>Result</h3>
                  <div
                    className={`status-badge large ${
                      selectedPrediction.prediction?.label === "tumor"
                        ? "badge-tumor"
                        : "badge-no-tumor"
                    }`}
                  >
                    {selectedPrediction.prediction?.label === "tumor"
                      ? "🔴 TUMOR DETECTED"
                      : "🟢 NO TUMOR DETECTED"}
                  </div>
                </div>
                <div className="detail-section">
                  <h3>Confidence</h3>
                  <div className="confidence-display">
                    {(selectedPrediction.prediction?.confidence * 100 || 0).toFixed(2)}%
                  </div>
                </div>
                {selectedPrediction.prediction?.prob_tumor && (
                  <div className="detail-section">
                    <h3>Probabilities</h3>
                    <div className="probabilities">
                      <div>
                        Tumor:{" "}
                        {(selectedPrediction.prediction.prob_tumor * 100).toFixed(2)}%
                      </div>
                      <div>
                        No Tumor:{" "}
                        {(selectedPrediction.prediction.prob_no_tumor * 100).toFixed(2)}%
                      </div>
                    </div>
                  </div>
                )}
                <div className="detail-section">
                  <h3>Scan Information</h3>
                  <div className="info-grid">
                    <div>
                      <strong>Date:</strong>{" "}
                      {new Date(
                        selectedPrediction.timestamp || Date.now()
                      ).toLocaleString()}
                    </div>
                    {selectedPrediction.filename && (
                      <div>
                        <strong>File:</strong> {selectedPrediction.filename}
                      </div>
                    )}
                  </div>
                </div>
              </div>
              <button
                className="close-modal-btn"
                onClick={() => setSelectedPrediction(null)}
              >
                Close
              </button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

