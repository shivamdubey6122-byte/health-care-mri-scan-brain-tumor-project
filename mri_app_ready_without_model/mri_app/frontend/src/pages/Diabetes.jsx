import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  Activity,
  Eye,
  Heart,
  TrendingUp,
  AlertCircle,
  CheckCircle,
  Upload,
  Calculator,
} from "lucide-react";
import "./Diabetes.css";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function Diabetes() {
  const [activeTab, setActiveTab] = useState("diabetes");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  // Type 2 Diabetes Form
  const [diabetesForm, setDiabetesForm] = useState({
    Pregnancies: "",
    Glucose: "",
    BloodPressure: "",
    SkinThickness: "",
    Insulin: "",
    BMI: "",
    DiabetesPedigreeFunction: "",
    Age: "",
  });

  // Kidney Risk Form
  const [kidneyForm, setKidneyForm] = useState({
    Age: "",
    Gender: "",
    Diabetes: "",
    Hypertension: "",
    Creatinine: "",
    Albumin: "",
    Hemoglobin: "",
    Glucose: "",
    BMI: "",
  });

  // Obesity Risk Form
  const [obesityForm, setObesityForm] = useState({
    Age: "",
    Gender: "",
    Height: "",
    Weight: "",
    WaistCircumference: "",
    PhysicalActivity: "",
    FamilyHistory: "",
  });

  const handleDiabetesChange = (e) => {
    setDiabetesForm({
      ...diabetesForm,
      [e.target.name]: e.target.value,
    });
  };

  const handleKidneyChange = (e) => {
    setKidneyForm({
      ...kidneyForm,
      [e.target.name]: e.target.value,
    });
  };

  const handleObesityChange = (e) => {
    setObesityForm({
      ...obesityForm,
      [e.target.name]: e.target.value,
    });
  };

  const handleDiabetesSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const response = await fetch(`${API_BASE_URL}/predict/diabetes`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          Pregnancies: parseInt(diabetesForm.Pregnancies),
          Glucose: parseInt(diabetesForm.Glucose),
          BloodPressure: parseInt(diabetesForm.BloodPressure),
          SkinThickness: parseInt(diabetesForm.SkinThickness),
          Insulin: parseInt(diabetesForm.Insulin),
          BMI: parseFloat(diabetesForm.BMI),
          DiabetesPedigreeFunction: parseFloat(diabetesForm.DiabetesPedigreeFunction),
          Age: parseInt(diabetesForm.Age),
        }),
      });

      const data = await response.json();
      setResult({
        type: "diabetes",
        ...data,
      });
    } catch (error) {
      setResult({
        type: "error",
        message: "Error predicting diabetes risk. Please try again.",
      });
    } finally {
      setLoading(false);
    }
  };

  const handleKidneySubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const response = await fetch(`${API_BASE_URL}/predict/kidney-failure-risk`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          Age: parseInt(kidneyForm.Age),
          Gender: parseInt(kidneyForm.Gender),
          Diabetes: parseInt(kidneyForm.Diabetes),
          Hypertension: parseInt(kidneyForm.Hypertension),
          Creatinine: parseFloat(kidneyForm.Creatinine),
          Albumin: parseFloat(kidneyForm.Albumin),
          Hemoglobin: parseFloat(kidneyForm.Hemoglobin),
          Glucose: parseFloat(kidneyForm.Glucose),
          BMI: parseFloat(kidneyForm.BMI),
        }),
      });

      const data = await response.json();
      setResult({
        type: "kidney",
        ...data,
      });
    } catch (error) {
      setResult({
        type: "error",
        message: "Error predicting kidney failure risk. Please try again.",
      });
    } finally {
      setLoading(false);
    }
  };

  const handleObesitySubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const response = await fetch(`${API_BASE_URL}/predict/obesity-complications`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          Age: parseInt(obesityForm.Age),
          Gender: parseInt(obesityForm.Gender),
          Height: parseFloat(obesityForm.Height),
          Weight: parseFloat(obesityForm.Weight),
          WaistCircumference: parseFloat(obesityForm.WaistCircumference),
          PhysicalActivity: parseInt(obesityForm.PhysicalActivity),
          FamilyHistory: parseInt(obesityForm.FamilyHistory),
        }),
      });

      const data = await response.json();
      setResult({
        type: "obesity",
        ...data,
      });
    } catch (error) {
      setResult({
        type: "error",
        message: "Error predicting obesity complications. Please try again.",
      });
    } finally {
      setLoading(false);
    }
  };

  const handleRetinopathyUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setLoading(true);
    setResult(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API_BASE_URL}/predict/diabetic-retinopathy`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      setResult({
        type: "retinopathy",
        ...data,
      });
    } catch (error) {
      setResult({
        type: "error",
        message: "Error analyzing eye scan. Please try again.",
      });
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: "diabetes", label: "Type 2 Diabetes Risk", icon: Activity },
    { id: "retinopathy", label: "Diabetic Retinopathy", icon: Eye },
    { id: "kidney", label: "Kidney Failure Risk", icon: Heart },
    { id: "obesity", label: "Obesity Complications", icon: TrendingUp },
  ];

  return (
    <div className="diabetes-page">
      <motion.div
        className="diabetes-header"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1>Diabetes & Metabolic Disorders</h1>
        <p>AI-powered prediction and risk assessment for diabetes-related conditions</p>
      </motion.div>

      {/* Tabs */}
      <div className="diabetes-tabs">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          return (
            <motion.button
              key={tab.id}
              className={`tab-button ${activeTab === tab.id ? "active" : ""}`}
              onClick={() => {
                setActiveTab(tab.id);
                setResult(null);
              }}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <Icon size={20} />
              {tab.label}
            </motion.button>
          );
        })}
      </div>

      {/* Content Area */}
      <div className="diabetes-content">
        {/* Type 2 Diabetes Risk */}
        {activeTab === "diabetes" && (
          <motion.div
            className="diabetes-form-container"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <h2>Type 2 Diabetes Risk Prediction</h2>
            <form onSubmit={handleDiabetesSubmit} className="diabetes-form">
              <div className="form-grid">
                <div className="form-group">
                  <label>Number of Pregnancies</label>
                  <input
                    type="number"
                    name="Pregnancies"
                    value={diabetesForm.Pregnancies}
                    onChange={handleDiabetesChange}
                    required
                    min="0"
                    placeholder="Enter number"
                  />
                </div>

                <div className="form-group">
                  <label>Glucose Level (mg/dL)</label>
                  <input
                    type="number"
                    name="Glucose"
                    value={diabetesForm.Glucose}
                    onChange={handleDiabetesChange}
                    required
                    min="0"
                    placeholder="Enter glucose level"
                  />
                </div>

                <div className="form-group">
                  <label>Blood Pressure (mmHg)</label>
                  <input
                    type="number"
                    name="BloodPressure"
                    value={diabetesForm.BloodPressure}
                    onChange={handleDiabetesChange}
                    required
                    min="0"
                    placeholder="Enter blood pressure"
                  />
                </div>

                <div className="form-group">
                  <label>Skin Thickness (mm)</label>
                  <input
                    type="number"
                    name="SkinThickness"
                    value={diabetesForm.SkinThickness}
                    onChange={handleDiabetesChange}
                    required
                    min="0"
                    placeholder="Enter skin thickness"
                  />
                </div>

                <div className="form-group">
                  <label>Insulin Level (μU/mL)</label>
                  <input
                    type="number"
                    name="Insulin"
                    value={diabetesForm.Insulin}
                    onChange={handleDiabetesChange}
                    required
                    min="0"
                    placeholder="Enter insulin level"
                  />
                </div>

                <div className="form-group">
                  <label>BMI Value</label>
                  <input
                    type="number"
                    name="BMI"
                    value={diabetesForm.BMI}
                    onChange={handleDiabetesChange}
                    required
                    min="0"
                    step="0.1"
                    placeholder="Enter BMI"
                  />
                </div>

                <div className="form-group">
                  <label>Diabetes Pedigree Function</label>
                  <input
                    type="number"
                    name="DiabetesPedigreeFunction"
                    value={diabetesForm.DiabetesPedigreeFunction}
                    onChange={handleDiabetesChange}
                    required
                    min="0"
                    step="0.01"
                    placeholder="Enter value"
                  />
                </div>

                <div className="form-group">
                  <label>Age of the Person</label>
                  <input
                    type="number"
                    name="Age"
                    value={diabetesForm.Age}
                    onChange={handleDiabetesChange}
                    required
                    min="0"
                    placeholder="Enter age"
                  />
                </div>
              </div>

              <motion.button
                type="submit"
                className="submit-button"
                disabled={loading}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                {loading ? "Processing..." : "Diabetes Test Result"}
                <Calculator size={20} />
              </motion.button>
            </form>
          </motion.div>
        )}

        {/* Diabetic Retinopathy */}
        {activeTab === "retinopathy" && (
          <motion.div
            className="diabetes-form-container"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <h2>Diabetic Retinopathy Detection</h2>
            <p className="form-description">
              Upload an eye scan image to detect diabetic retinopathy. This feature analyzes
              retinal images for signs of diabetic eye disease.
            </p>
            <div className="upload-area">
              <label className="upload-label">
                <Upload size={32} />
                <span>Click to upload eye scan image</span>
                <input
                  type="file"
                  accept="image/*"
                  onChange={handleRetinopathyUpload}
                  style={{ display: "none" }}
                />
              </label>
            </div>
          </motion.div>
        )}

        {/* Kidney Failure Risk */}
        {activeTab === "kidney" && (
          <motion.div
            className="diabetes-form-container"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <h2>Kidney Failure Risk in Diabetics</h2>
            <form onSubmit={handleKidneySubmit} className="diabetes-form">
              <div className="form-grid">
                <div className="form-group">
                  <label>Age</label>
                  <input
                    type="number"
                    name="Age"
                    value={kidneyForm.Age}
                    onChange={handleKidneyChange}
                    required
                    min="0"
                    placeholder="Enter age"
                  />
                </div>

                <div className="form-group">
                  <label>Gender</label>
                  <select
                    name="Gender"
                    value={kidneyForm.Gender}
                    onChange={handleKidneyChange}
                    required
                  >
                    <option value="">Select</option>
                    <option value="0">Female</option>
                    <option value="1">Male</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Diabetes</label>
                  <select
                    name="Diabetes"
                    value={kidneyForm.Diabetes}
                    onChange={handleKidneyChange}
                    required
                  >
                    <option value="">Select</option>
                    <option value="0">No</option>
                    <option value="1">Yes</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Hypertension</label>
                  <select
                    name="Hypertension"
                    value={kidneyForm.Hypertension}
                    onChange={handleKidneyChange}
                    required
                  >
                    <option value="">Select</option>
                    <option value="0">No</option>
                    <option value="1">Yes</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Creatinine (mg/dL)</label>
                  <input
                    type="number"
                    name="Creatinine"
                    value={kidneyForm.Creatinine}
                    onChange={handleKidneyChange}
                    required
                    min="0"
                    step="0.1"
                    placeholder="Enter creatinine level"
                  />
                </div>

                <div className="form-group">
                  <label>Albumin (g/dL)</label>
                  <input
                    type="number"
                    name="Albumin"
                    value={kidneyForm.Albumin}
                    onChange={handleKidneyChange}
                    required
                    min="0"
                    step="0.1"
                    placeholder="Enter albumin level"
                  />
                </div>

                <div className="form-group">
                  <label>Hemoglobin (g/dL)</label>
                  <input
                    type="number"
                    name="Hemoglobin"
                    value={kidneyForm.Hemoglobin}
                    onChange={handleKidneyChange}
                    required
                    min="0"
                    step="0.1"
                    placeholder="Enter hemoglobin level"
                  />
                </div>

                <div className="form-group">
                  <label>Glucose (mg/dL)</label>
                  <input
                    type="number"
                    name="Glucose"
                    value={kidneyForm.Glucose}
                    onChange={handleKidneyChange}
                    required
                    min="0"
                    placeholder="Enter glucose level"
                  />
                </div>

                <div className="form-group">
                  <label>BMI</label>
                  <input
                    type="number"
                    name="BMI"
                    value={kidneyForm.BMI}
                    onChange={handleKidneyChange}
                    required
                    min="0"
                    step="0.1"
                    placeholder="Enter BMI"
                  />
                </div>
              </div>

              <motion.button
                type="submit"
                className="submit-button"
                disabled={loading}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                {loading ? "Processing..." : "Assess Kidney Failure Risk"}
                <Calculator size={20} />
              </motion.button>
            </form>
          </motion.div>
        )}

        {/* Obesity Complications */}
        {activeTab === "obesity" && (
          <motion.div
            className="diabetes-form-container"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <h2>Obesity-Related Complications Risk</h2>
            <form onSubmit={handleObesitySubmit} className="diabetes-form">
              <div className="form-grid">
                <div className="form-group">
                  <label>Age</label>
                  <input
                    type="number"
                    name="Age"
                    value={obesityForm.Age}
                    onChange={handleObesityChange}
                    required
                    min="0"
                    placeholder="Enter age"
                  />
                </div>

                <div className="form-group">
                  <label>Gender</label>
                  <select
                    name="Gender"
                    value={obesityForm.Gender}
                    onChange={handleObesityChange}
                    required
                  >
                    <option value="">Select</option>
                    <option value="0">Female</option>
                    <option value="1">Male</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Height (cm)</label>
                  <input
                    type="number"
                    name="Height"
                    value={obesityForm.Height}
                    onChange={handleObesityChange}
                    required
                    min="0"
                    step="0.1"
                    placeholder="Enter height in cm"
                  />
                </div>

                <div className="form-group">
                  <label>Weight (kg)</label>
                  <input
                    type="number"
                    name="Weight"
                    value={obesityForm.Weight}
                    onChange={handleObesityChange}
                    required
                    min="0"
                    step="0.1"
                    placeholder="Enter weight in kg"
                  />
                </div>

                <div className="form-group">
                  <label>Waist Circumference (cm)</label>
                  <input
                    type="number"
                    name="WaistCircumference"
                    value={obesityForm.WaistCircumference}
                    onChange={handleObesityChange}
                    required
                    min="0"
                    step="0.1"
                    placeholder="Enter waist circumference"
                  />
                </div>

                <div className="form-group">
                  <label>Physical Activity Level</label>
                  <select
                    name="PhysicalActivity"
                    value={obesityForm.PhysicalActivity}
                    onChange={handleObesityChange}
                    required
                  >
                    <option value="">Select</option>
                    <option value="0">Low</option>
                    <option value="1">Moderate</option>
                    <option value="2">High</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Family History of Obesity</label>
                  <select
                    name="FamilyHistory"
                    value={obesityForm.FamilyHistory}
                    onChange={handleObesityChange}
                    required
                  >
                    <option value="">Select</option>
                    <option value="0">No</option>
                    <option value="1">Yes</option>
                  </select>
                </div>
              </div>

              <motion.button
                type="submit"
                className="submit-button"
                disabled={loading}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                {loading ? "Processing..." : "Assess Obesity Complications Risk"}
                <Calculator size={20} />
              </motion.button>
            </form>
          </motion.div>
        )}

        {/* Results */}
        {result && (
          <motion.div
            className="result-box"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
          >
            {result.type === "error" ? (
              <div className="result-error">
                <AlertCircle size={32} />
                <p>{result.message}</p>
              </div>
            ) : result.type === "diabetes" ? (
              <div className="result-content">
                <div className={`result-status ${result.prediction === "diabetic" ? "diabetic" : "not-diabetic"}`}>
                  {result.prediction === "diabetic" ? (
                    <AlertCircle size={32} />
                  ) : (
                    <CheckCircle size={32} />
                  )}
                  <h3>{result.message}</h3>
                </div>
                <div className="result-details">
                  <div className="result-item">
                    <span>Risk Level:</span>
                    <span className={`risk-badge ${result.risk_level.toLowerCase()}`}>
                      {result.risk_level}
                    </span>
                  </div>
                  <div className="result-item">
                    <span>Risk Score:</span>
                    <span>{(result.risk_score * 100).toFixed(1)}%</span>
                  </div>
                  <div className="result-item">
                    <span>Confidence:</span>
                    <span>{(result.confidence * 100).toFixed(1)}%</span>
                  </div>
                  <div className="result-recommendation">
                    <strong>Recommendation:</strong>
                    <p>{result.recommendation}</p>
                  </div>
                </div>
              </div>
            ) : result.type === "retinopathy" ? (
              <div className="result-content">
                <div className="result-status">
                  <Eye size={32} />
                  <h3>{result.message}</h3>
                </div>
                <div className="result-details">
                  <div className="result-item">
                    <span>Prediction:</span>
                    <span>{result.prediction === "no_retinopathy" ? "No Retinopathy Detected" : "Retinopathy Detected"}</span>
                  </div>
                  <div className="result-item">
                    <span>Confidence:</span>
                    <span>{(result.confidence * 100).toFixed(1)}%</span>
                  </div>
                  {result.note && (
                    <div className="result-recommendation">
                      <p>{result.note}</p>
                    </div>
                  )}
                </div>
              </div>
            ) : result.type === "kidney" ? (
              <div className="result-content">
                <div className={`result-status ${result.risk_level.toLowerCase()}`}>
                  <Heart size={32} />
                  <h3>{result.message}</h3>
                </div>
                <div className="result-details">
                  <div className="result-item">
                    <span>Risk Level:</span>
                    <span className={`risk-badge ${result.risk_level.toLowerCase()}`}>
                      {result.risk_level}
                    </span>
                  </div>
                  <div className="result-item">
                    <span>Risk Score:</span>
                    <span>{(result.risk_score * 100).toFixed(1)}%</span>
                  </div>
                  <div className="result-item">
                    <span>Risk Factors:</span>
                    <span>{result.risk_factors_count}</span>
                  </div>
                  <div className="result-recommendation">
                    <strong>Recommendation:</strong>
                    <p>{result.recommendation}</p>
                  </div>
                </div>
              </div>
            ) : result.type === "obesity" ? (
              <div className="result-content">
                <div className={`result-status ${result.risk_level.toLowerCase()}`}>
                  <TrendingUp size={32} />
                  <h3>{result.message}</h3>
                </div>
                <div className="result-details">
                  <div className="result-item">
                    <span>BMI:</span>
                    <span>{result.bmi.toFixed(1)}</span>
                  </div>
                  <div className="result-item">
                    <span>BMI Category:</span>
                    <span>{result.bmi_category}</span>
                  </div>
                  <div className="result-item">
                    <span>Risk Level:</span>
                    <span className={`risk-badge ${result.risk_level.toLowerCase()}`}>
                      {result.risk_level}
                    </span>
                  </div>
                  <div className="result-item">
                    <span>Risk Score:</span>
                    <span>{(result.risk_score * 100).toFixed(1)}%</span>
                  </div>
                  {result.potential_complications && result.potential_complications.length > 0 && (
                    <div className="result-item">
                      <span>Potential Complications:</span>
                      <ul>
                        {result.potential_complications.map((comp, idx) => (
                          <li key={idx}>{comp}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                  <div className="result-recommendation">
                    <strong>Recommendation:</strong>
                    <p>{result.recommendation}</p>
                  </div>
                </div>
              </div>
            ) : null}
          </motion.div>
        )}
      </div>
    </div>
  );
}

