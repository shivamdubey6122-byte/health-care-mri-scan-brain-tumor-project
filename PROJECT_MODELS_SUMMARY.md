# 📋 Complete List of Models in Your Project

## Overview

Your project contains **5 prediction/assessment systems**, of which **2 are trained machine learning models** and **3 are rule-based calculation systems**.

---

## 🤖 **TRAINED MACHINE LEARNING MODELS**

### **1. Brain Tumor Detection Model**

**Model Name:** **MobileNetV2** (Transfer Learning)

**Type:** Deep Learning - Convolutional Neural Network (CNN)

**Architecture:**
- **Base Model:** MobileNetV2 (pretrained on ImageNet)
- **Transfer Learning:** Two-phase training approach
- **Classification Head:** Custom Dense layers (512 → 256 → 128 → 1)
- **Framework:** TensorFlow/Keras

**File Names:**
- `brain_tumor_classifier_best_accuracy.keras` (Priority 1)
- `brain_tumor_classifier_best.keras` (Priority 2)
- `brain_tumor_classifier.keras` (Priority 3)
- `brainTumor.keras` (Fallback)
- `brain_tumor_kaggle_best.keras` (Alternative)

**Location:** `mri_app/backend/my_project_folder/`

**Purpose:** Binary classification of brain MRI images (Tumor/No Tumor)

**Input:** 128×128×1 grayscale MRI images

**Output:** Binary prediction with confidence score (0-100%)

**Accuracy:** 98.45%

---

### **2. Type 2 Diabetes Risk Prediction Model**

**Model Name:** **Random Forest Classifier**

**Type:** Machine Learning - Ensemble Learning

**Architecture:**
- **Algorithm:** Random Forest (100 estimators)
- **Max Depth:** 10
- **Class Weight:** 'balanced'
- **Framework:** Scikit-learn

**File Names:**
- `diabetes_classifier.pkl` (Model)
- `diabetes_scaler.pkl` (Feature Scaler - StandardScaler)

**Location:** `mri_app/backend/my_project_folder/`

**Purpose:** Predict Type 2 diabetes risk based on clinical parameters

**Input Features (8):**
1. Pregnancies
2. Glucose
3. BloodPressure
4. SkinThickness
5. Insulin
6. BMI
7. DiabetesPedigreeFunction
8. Age

**Output:** Binary prediction (Diabetic/Not Diabetic) with risk probability

**Preprocessing:** StandardScaler (Z-score normalization)

---

## 📊 **RULE-BASED CALCULATION SYSTEMS**

### **3. Kidney Failure Risk Assessment**

**Model Name:** **Rule-Based Scoring System**

**Type:** Clinical Risk Calculator (Not Machine Learning)

**File:** No separate file - logic embedded in `app.py`

**Purpose:** Assess kidney failure risk in diabetics

**Calculation Method:** Weighted risk factor scoring

**Risk Factors (8 total):**
- Age (>60: +1.0, >45: +0.5)
- Diabetes status (+2.0)
- Hypertension (+1.5)
- Creatinine (>1.3: +1.5, >1.0: +0.5)
- Albumin (<3.5: +1.0)
- Hemoglobin (<12: +1.0)
- Glucose (>126: +1.0)
- BMI (>30: +0.5)

**Max Risk Score:** 8.0 points

**Risk Level Classification:**
- Low: < 30%
- Moderate: 30-59%
- High: ≥ 60%

**Output:** Risk score (0-100%) and risk level

---

### **4. Obesity-Related Complications Risk Assessment**

**Model Name:** **Rule-Based Scoring System**

**Type:** Clinical Risk Calculator (Not Machine Learning)

**File:** No separate file - logic embedded in `app.py`

**Purpose:** Assess obesity-related complications risk

**Calculation Method:** Weighted risk factor scoring with BMI classification

**Risk Factors (5 categories):**
- **BMI Category:**
  - Class III (≥40): +3.0
  - Class II (35-40): +2.5
  - Class I (30-35): +2.0
  - Overweight (25-30): +1.0
- **Waist Circumference:** +1.5 (>102cm men, >88cm women)
- **Physical Activity:** +1.0 (Low), +0.5 (Moderate)
- **Family History:** +0.5
- **Age:** +0.5 (>50 years)

**Max Risk Score:** 6.0 points

**Complications Identified:**
- Type 2 Diabetes (>50%)
- Cardiovascular Disease (>40%)
- Hypertension (>50%)
- Sleep Apnea (>60%)
- Joint Problems (>50%)

**Risk Level Classification:**
- Low: < 30%
- Moderate: 30-59%
- High: ≥ 60%

**Output:** BMI, risk score, risk level, and potential complications list

---

### **5. Diabetic Retinopathy Detection**

**Model Name:** **Placeholder (No Model Yet)**

**Type:** Under Development

**File:** No model file exists

**Purpose:** Detect diabetic retinopathy from eye scan images

**Current Status:** Returns placeholder response

**Note:** Requires specialized eye scan model (future implementation)

---

## 📁 **MODEL FILES SUMMARY**

### **Brain Tumor Models** (Keras format)
1. `brain_tumor_classifier_best_accuracy.keras` ⭐ (Primary)
2. `brain_tumor_classifier_best.keras`
3. `brain_tumor_classifier.keras`
4. `brainTumor.keras` (Legacy)
5. `brain_tumor_kaggle_best.keras` (Alternative source)

### **Diabetes Models** (Pickle format)
1. `diabetes_classifier.pkl` (Random Forest model)
2. `diabetes_scaler.pkl` (StandardScaler)

---

## 🎯 **MODEL COUNT SUMMARY**

| Category | Count |
|----------|-------|
| **Trained Deep Learning Models** | 1 (MobileNetV2) |
| **Trained ML Models** | 1 (Random Forest) |
| **Rule-Based Systems** | 2 (Kidney Risk, Obesity Risk) |
| **Placeholder Systems** | 1 (Diabetic Retinopathy) |
| **Total Prediction Systems** | **5** |
| **Total Trained Models** | **2** |

---

## 🔑 **Key Points for Presentation**

1. **Primary Model:** MobileNetV2 for Brain Tumor Detection (98.45% accuracy)
2. **Secondary Model:** Random Forest for Diabetes Prediction
3. **Supporting Systems:** Rule-based clinical calculators for risk assessment
4. **All Models Location:** `mri_app/backend/my_project_folder/`

---

*Last Updated: Based on current codebase analysis*

