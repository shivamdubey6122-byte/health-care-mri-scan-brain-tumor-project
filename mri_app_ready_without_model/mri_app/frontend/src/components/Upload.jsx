import React, { useState } from "react";
import { predictMRI } from "../api";
import { useAuth } from "../context/AuthContext";
import { getUserData, setUserData } from "../utils/storage";
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";

export default function Upload() {
  const { user } = useAuth();
  const [file, setFile] = useState(null);
  const [filePreview, setFilePreview] = useState(null);
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setResponse(null);
      // Create preview
      const reader = new FileReader();
      reader.onloadend = () => {
        setFilePreview(reader.result);
      };
      reader.readAsDataURL(selectedFile);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      alert("Please select an MRI file first.");
      return;
    }

    setLoading(true);
    setResponse(null);

    try {
      const result = await predictMRI(file);
      setResponse(result);
      
      // Save to history (user-specific)
      const userId = user?.id || user?.email;
      const prediction = {
        id: Date.now(),
        ...result,
        timestamp: Date.now(),
        filename: file.name,
      };
      const existing = getUserData("predictions", userId, []);
      setUserData("predictions", userId, [...existing, prediction]);
    } catch (err) {
      console.error("Prediction error:", err);
      const errorMessage = err.message || "Prediction failed. Check console for details.";
      alert(`Prediction failed: ${errorMessage}\n\nCommon issues:\n- Backend not running (start with: python -m uvicorn app:app --reload --port 8000)\n- Model not loaded (check backend logs)\n- Invalid image format\n- CORS error (check backend CORS settings)`);
    }

    setLoading(false);
  };

  const label = response?.prediction?.label;
  const confidence = response?.prediction?.confidence;
  const probTumor = response?.prediction?.prob_tumor || (label === "tumor" ? confidence : 1 - confidence);
  const probNoTumor = response?.prediction?.prob_no_tumor || (label === "no_tumor" ? confidence : 1 - confidence);

  // Chart data
  const pieData = [
    { name: "Tumor", value: (probTumor * 100).toFixed(1), percentage: probTumor },
    { name: "No Tumor", value: (probNoTumor * 100).toFixed(1), percentage: probNoTumor },
  ];

  const barData = [
    { name: "Tumor", probability: parseFloat((probTumor * 100).toFixed(1)) },
    { name: "No Tumor", probability: parseFloat((probNoTumor * 100).toFixed(1)) },
  ];

  const COLORS = ["#dc2626", "#16a34a"];

  // Medical recommendations
  const getRecommendations = () => {
    if (label === "tumor") {
      return [
        "⚠️ Consult with a neurologist or neurosurgeon immediately",
        "📋 Schedule a comprehensive neurological examination",
        "🔬 Further diagnostic tests may be required (CT scan, MRI with contrast, biopsy)",
        "💊 Follow your doctor's treatment plan strictly",
        "📝 Keep all medical records and imaging studies organized",
        "👥 Consider getting a second opinion from another specialist",
        "🏥 Prepare for potential treatment options (surgery, radiation, chemotherapy)",
      ];
    } else {
      return [
        "✅ No tumor detected in this scan",
        "🩺 Continue regular health checkups as recommended",
        "📋 Maintain a healthy lifestyle with proper diet and exercise",
        "🧠 Monitor for any neurological symptoms",
        "📅 Follow up with your healthcare provider if you experience any concerns",
        "💡 This is a screening tool - always consult a medical professional for diagnosis",
      ];
    }
  };

  return (
    <div className="upload-page">
      <div className="card">
        <h1 className="title">🧠 NEUROHEAL - Brain Tumor Detection System</h1>
        <p className="subtitle">
          Upload a brain MRI scan to analyze for possible tumors
        </p>

      <div className="form-section">
        <label className="file-label">
          📁 Select MRI File
          <input
            type="file"
            className="file-input"
            accept=".png,.jpg,.jpeg,.dcm,.nii,.nii.gz"
            onChange={handleFileChange}
          />
        </label>

        {filePreview && (
          <div className="image-preview">
            <img src={filePreview} alt="Preview" />
            <p className="file-name">📄 {file.name}</p>
          </div>
        )}

        <button
          className={`primary-button ${loading ? "button-disabled" : ""}`}
          onClick={handleUpload}
          disabled={loading}
        >
          {loading ? "🔍 Analyzing..." : "🚀 Run Prediction"}
        </button>
      </div>

      {response && (
        <div className="result-container">
          {/* Main Result Card */}
          <div className={`result-card ${label === "tumor" ? "result-tumor" : "result-no-tumor"}`}>
            <h2 className="result-title">📊 Prediction Result</h2>

            <div className="result-status-container">
              <div className={`status-badge ${label === "tumor" ? "badge-tumor" : "badge-no-tumor"}`}>
                {label === "tumor" ? "🔴 TUMOR DETECTED" : "🟢 NO TUMOR DETECTED"}
              </div>
              
              <div className="confidence-display">
                <div className="confidence-label">Confidence Level</div>
                <div className="confidence-value">
                  {(confidence * 100).toFixed(2)}%
                </div>
                <div className="confidence-bar-container">
                  <div 
                    className={`confidence-bar ${label === "tumor" ? "bar-tumor" : "bar-no-tumor"}`}
                    style={{ width: `${confidence * 100}%` }}
                  ></div>
                </div>
              </div>
            </div>

            {/* Probability Breakdown */}
            <div className="probability-breakdown">
              <div className="prob-item">
                <span className="prob-label">Tumor Probability:</span>
                <span className="prob-value tumor-prob">{(probTumor * 100).toFixed(2)}%</span>
              </div>
              <div className="prob-item">
                <span className="prob-label">No Tumor Probability:</span>
                <span className="prob-value no-tumor-prob">{(probNoTumor * 100).toFixed(2)}%</span>
              </div>
            </div>
          </div>

          {/* Prediction Graph */}
          <div className="chart-container">
            <h3 className="chart-title">📈 Prediction Visualization</h3>
            
            <div className="charts-grid">
              {/* Pie Chart */}
              <div className="chart-box">
                <h4 className="chart-subtitle">Probability Distribution</h4>
                <ResponsiveContainer width="100%" height={200}>
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, value }) => `${name}: ${value}%`}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="percentage"
                    >
                      {pieData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index]} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value) => `${(value * 100).toFixed(2)}%`} />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              {/* Bar Chart */}
              <div className="chart-box">
                <h4 className="chart-subtitle">Probability Comparison</h4>
                <ResponsiveContainer width="100%" height={200}>
                  <BarChart data={barData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis domain={[0, 100]} />
                    <Tooltip formatter={(value) => `${value}%`} />
                    <Bar dataKey="probability" radius={[8, 8, 0, 0]}>
                      {barData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index]} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Medical Recommendations */}
          <div className="recommendations-container">
            <h3 className="recommendations-title">💡 Recommended Next Steps</h3>
            <ul className="recommendations-list">
              {getRecommendations().map((rec, index) => (
                <li key={index} className="recommendation-item">
                  {rec}
                </li>
              ))}
            </ul>
          </div>

          {/* Disclaimer */}
          <div className="disclaimer">
            <strong>⚠️ Important:</strong> This is an AI-powered screening tool and should not replace professional medical diagnosis. Always consult with qualified healthcare professionals for accurate diagnosis and treatment.
          </div>
        </div>
      )}
      </div>
    </div>
  );
}
