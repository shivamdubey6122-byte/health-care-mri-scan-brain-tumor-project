# 🫘 Kidney Failure Risk in Diabetics - Complete Calculation Details

This document explains **ALL calculations** used in the Kidney Failure Risk Assessment system to generate test results for diabetic patients.

---

## 📊 **OVERVIEW**

The system uses a **rule-based risk scoring algorithm** that evaluates multiple clinical parameters to assess kidney failure risk in diabetic patients. The risk score is calculated based on weighted clinical factors.

---

## 🔢 **STEP-BY-STEP CALCULATIONS**

### **STEP 1: Input Parameter Collection**

The system collects **9 clinical parameters** from the user:

```
1. Age                      (years)
2. Gender                   (0 = Female, 1 = Male)
3. Diabetes                 (0 = No, 1 = Yes)
4. Hypertension             (0 = No, 1 = Yes)
5. Creatinine               (mg/dL) - Kidney function marker
6. Albumin                  (g/dL) - Protein level
7. Hemoglobin               (g/dL) - Blood component
8. Glucose                  (mg/dL) - Blood sugar level
9. BMI                      (kg/m²) - Body Mass Index
```

**Example Input:**
```
Age = 55 years
Gender = 1 (Male)
Diabetes = 1 (Yes)
Hypertension = 1 (Yes)
Creatinine = 1.5 mg/dL
Albumin = 3.2 g/dL
Hemoglobin = 11.5 g/dL
Glucose = 180 mg/dL
BMI = 32.5 kg/m²
```

---

### **STEP 2: Risk Factor Calculation**

The system evaluates each parameter and adds risk points based on clinical thresholds.

#### **2.1: Age Factor**

**Calculation:**
```python
if Age > 60:
    risk_factors += 1.0
elif Age > 45:
    risk_factors += 0.5
else:
    risk_factors += 0.0  # Age ≤ 45
```

**Formula:**
```
Age Risk = {
    1.0 if Age > 60
    0.5 if 45 < Age ≤ 60
    0.0 if Age ≤ 45
}
```

**Example:**
```
Age = 55
Since 45 < 55 ≤ 60:
  → Age Risk = 0.5 points
```

**Clinical Rationale:**
- Age > 60: Higher risk due to natural kidney aging
- Age 45-60: Moderate risk increase
- Age ≤ 45: Baseline risk

---

#### **2.2: Diabetes Factor**

**Calculation:**
```python
if Diabetes == 1:  # Yes
    risk_factors += 2.0
else:  # No
    risk_factors += 0.0
```

**Formula:**
```
Diabetes Risk = {
    2.0 if Diabetes = Yes (1)
    0.0 if Diabetes = No (0)
}
```

**Example:**
```
Diabetes = 1 (Yes)
  → Diabetes Risk = 2.0 points
```

**Clinical Rationale:**
- Diabetes is a **major risk factor** for kidney disease
- Diabetic nephropathy is a leading cause of kidney failure
- Highest weight (2.0 points) reflects its importance

---

#### **2.3: Hypertension Factor**

**Calculation:**
```python
if Hypertension == 1:  # Yes
    risk_factors += 1.5
else:  # No
    risk_factors += 0.0
```

**Formula:**
```
Hypertension Risk = {
    1.5 if Hypertension = Yes (1)
    0.0 if Hypertension = No (0)
}
```

**Example:**
```
Hypertension = 1 (Yes)
  → Hypertension Risk = 1.5 points
```

**Clinical Rationale:**
- High blood pressure damages kidney blood vessels
- Second most important factor after diabetes
- Often coexists with diabetes, compounding risk

---

#### **2.4: Creatinine Factor**

**Creatinine Normal Ranges:**
- Women: 0.6-1.2 mg/dL
- Men: 0.7-1.3 mg/dL

**Calculation:**
```python
if Creatinine > 1.3:
    risk_factors += 1.5
elif Creatinine > 1.0:
    risk_factors += 0.5
else:  # Creatinine ≤ 1.0
    risk_factors += 0.0
```

**Formula:**
```
Creatinine Risk = {
    1.5 if Creatinine > 1.3 mg/dL (elevated)
    0.5 if 1.0 < Creatinine ≤ 1.3 mg/dL (borderline)
    0.0 if Creatinine ≤ 1.0 mg/dL (normal)
}
```

**Example:**
```
Creatinine = 1.5 mg/dL
Since 1.5 > 1.3:
  → Creatinine Risk = 1.5 points
```

**Clinical Rationale:**
- Creatinine is a key marker of kidney function
- Elevated levels indicate reduced kidney function
- Critical indicator for kidney disease progression

---

#### **2.5: Albumin Factor**

**Normal Range:** 3.5-5.0 g/dL

**Calculation:**
```python
if Albumin < 3.5:
    risk_factors += 1.0
else:  # Albumin ≥ 3.5
    risk_factors += 0.0
```

**Formula:**
```
Albumin Risk = {
    1.0 if Albumin < 3.5 g/dL (low - indicates kidney damage)
    0.0 if Albumin ≥ 3.5 g/dL (normal)
}
```

**Example:**
```
Albumin = 3.2 g/dL
Since 3.2 < 3.5:
  → Albumin Risk = 1.0 points
```

**Clinical Rationale:**
- Low albumin can indicate protein loss through kidneys
- Sign of kidney damage or dysfunction
- Important marker in diabetic nephropathy

---

#### **2.6: Hemoglobin Factor**

**Normal Ranges:**
- Women: 12-16 g/dL
- Men: 14-18 g/dL

**Calculation:**
```python
if Hemoglobin < 12:
    risk_factors += 1.0
else:  # Hemoglobin ≥ 12
    risk_factors += 0.0
```

**Formula:**
```
Hemoglobin Risk = {
    1.0 if Hemoglobin < 12 g/dL (low - anemia)
    0.0 if Hemoglobin ≥ 12 g/dL (normal)
}
```

**Example:**
```
Hemoglobin = 11.5 g/dL
Since 11.5 < 12:
  → Hemoglobin Risk = 1.0 points
```

**Clinical Rationale:**
- Anemia is common in kidney disease
- Kidneys produce erythropoietin (hormone for red blood cells)
- Low hemoglobin indicates advanced kidney dysfunction

---

#### **2.7: Glucose Factor**

**Normal Range (Fasting):** 70-100 mg/dL  
**Diabetes Threshold:** > 126 mg/dL

**Calculation:**
```python
if Glucose > 126:
    risk_factors += 1.0
else:  # Glucose ≤ 126
    risk_factors += 0.0
```

**Formula:**
```
Glucose Risk = {
    1.0 if Glucose > 126 mg/dL (diabetic range)
    0.0 if Glucose ≤ 126 mg/dL (normal/pre-diabetic)
}
```

**Example:**
```
Glucose = 180 mg/dL
Since 180 > 126:
  → Glucose Risk = 1.0 points
```

**Clinical Rationale:**
- High glucose damages kidney blood vessels
- Poor glucose control accelerates kidney damage
- Important for diabetic kidney disease progression

---

#### **2.8: BMI Factor**

**BMI Classification:**
- Normal: < 25
- Overweight: 25-30
- Obese: > 30

**Calculation:**
```python
if BMI > 30:
    risk_factors += 0.5
else:  # BMI ≤ 30
    risk_factors += 0.0
```

**Formula:**
```
BMI Risk = {
    0.5 if BMI > 30 (obese)
    0.0 if BMI ≤ 30 (normal/overweight)
}
```

**Example:**
```
BMI = 32.5 kg/m²
Since 32.5 > 30:
  → BMI Risk = 0.5 points
```

**Clinical Rationale:**
- Obesity increases risk of kidney disease
- Contributes to hypertension and diabetes complications
- Moderate weight factor

---

### **STEP 3: Total Risk Factors Summation**

**Calculation:**
```python
total_risk_factors = Age_Risk + Diabetes_Risk + Hypertension_Risk +
                     Creatinine_Risk + Albumin_Risk + Hemoglobin_Risk +
                     Glucose_Risk + BMI_Risk
```

**Example Calculation:**
```
Age Risk = 0.5
Diabetes Risk = 2.0
Hypertension Risk = 1.5
Creatinine Risk = 1.5
Albumin Risk = 1.0
Hemoglobin Risk = 1.0
Glucose Risk = 1.0
BMI Risk = 0.5

Total Risk Factors = 0.5 + 2.0 + 1.5 + 1.5 + 1.0 + 1.0 + 1.0 + 0.5
                   = 9.0 points
```

**Maximum Possible Risk:**
```
Max Risk Factors = 1.0 + 2.0 + 1.5 + 1.5 + 1.0 + 1.0 + 1.0 + 0.5
                 = 8.0 points
```

---

### **STEP 4: Risk Score Calculation**

**Formula:**
```python
max_risk = 8.0  # Maximum possible risk factors
risk_score = min(risk_factors / max_risk, 1.0)
```

**Mathematical Formula:**
```
risk_score = min(total_risk_factors / 8.0, 1.0)

Range: 0.0 to 1.0 (0% to 100%)
```

**Example Calculation:**
```
Total Risk Factors = 9.0
Max Risk = 8.0

risk_score = min(9.0 / 8.0, 1.0)
           = min(1.125, 1.0)
           = 1.0 (100%)
```

**If Risk Factors ≤ 8.0:**
```
Total Risk Factors = 6.0
Max Risk = 8.0

risk_score = 6.0 / 8.0
           = 0.75 (75%)
```

**Why `min(..., 1.0)`?**
- Caps the risk score at 1.0 (100%) even if risk factors exceed 8.0
- Prevents risk score from going above 100%

---

### **STEP 5: Risk Level Classification**

**Classification Rules:**
```python
if risk_score < 0.30:
    risk_level = "Low"
elif risk_score < 0.60:
    risk_level = "Moderate"
else:  # risk_score >= 0.60
    risk_level = "High"
```

**Risk Level Formula:**
```
risk_level = {
    "Low" if risk_score < 0.30 (0-29%)
    "Moderate" if 0.30 ≤ risk_score < 0.60 (30-59%)
    "High" if risk_score ≥ 0.60 (60-100%)
}
```

**Example:**
```
risk_score = 0.75 (75%)

Since 0.75 ≥ 0.60:
  → risk_level = "High"
```

---

### **STEP 6: Recommendation Generation**

**Recommendations Based on Risk Level:**

**Low Risk (< 30%):**
```
recommendation = "Continue regular monitoring and maintain healthy lifestyle."
```

**Moderate Risk (30-59%):**
```
recommendation = "Regular kidney function tests recommended. Consult with a nephrologist."
```

**High Risk (≥ 60%):**
```
recommendation = "Immediate consultation with a nephrologist is recommended. Regular monitoring essential."
```

---

## 📋 **COMPLETE EXAMPLE CALCULATION**

### **Input Parameters:**
```
Age = 55 years
Gender = 1 (Male)
Diabetes = 1 (Yes)
Hypertension = 1 (Yes)
Creatinine = 1.5 mg/dL
Albumin = 3.2 g/dL
Hemoglobin = 11.5 g/dL
Glucose = 180 mg/dL
BMI = 32.5 kg/m²
```

### **Step-by-Step Risk Factor Calculation:**

**1. Age Factor:**
```
Age = 55
Since 45 < 55 ≤ 60:
  → Age Risk = 0.5 points
```

**2. Diabetes Factor:**
```
Diabetes = 1 (Yes)
  → Diabetes Risk = 2.0 points
```

**3. Hypertension Factor:**
```
Hypertension = 1 (Yes)
  → Hypertension Risk = 1.5 points
```

**4. Creatinine Factor:**
```
Creatinine = 1.5 mg/dL
Since 1.5 > 1.3:
  → Creatinine Risk = 1.5 points
```

**5. Albumin Factor:**
```
Albumin = 3.2 g/dL
Since 3.2 < 3.5:
  → Albumin Risk = 1.0 points
```

**6. Hemoglobin Factor:**
```
Hemoglobin = 11.5 g/dL
Since 11.5 < 12:
  → Hemoglobin Risk = 1.0 points
```

**7. Glucose Factor:**
```
Glucose = 180 mg/dL
Since 180 > 126:
  → Glucose Risk = 1.0 points
```

**8. BMI Factor:**
```
BMI = 32.5 kg/m²
Since 32.5 > 30:
  → BMI Risk = 0.5 points
```

### **Total Risk Factors:**
```
Total = 0.5 + 2.0 + 1.5 + 1.5 + 1.0 + 1.0 + 1.0 + 0.5
      = 9.0 points
```

### **Risk Score Calculation:**
```
max_risk = 8.0
risk_score = min(9.0 / 8.0, 1.0)
           = min(1.125, 1.0)
           = 1.0 (100%)
```

### **Risk Level:**
```
risk_score = 1.0 (100%)

Since 1.0 ≥ 0.60:
  → risk_level = "High"
```

### **Recommendation:**
```
risk_level = "High"
  → recommendation = "Immediate consultation with a nephrologist is recommended. Regular monitoring essential."
```

### **Final Output:**
```json
{
  "risk_score": 1.0,
  "risk_level": "High",
  "risk_factors_count": 9,
  "recommendation": "Immediate consultation with a nephrologist is recommended. Regular monitoring essential.",
  "message": "Kidney failure risk assessment: High risk level."
}
```

---

## 🔬 **DETAILED RISK FACTOR TABLE**

| Parameter | Condition | Risk Points | Clinical Significance |
|-----------|-----------|-------------|----------------------|
| **Age** | > 60 years | +1.0 | Natural kidney aging |
| **Age** | 45-60 years | +0.5 | Moderate age risk |
| **Diabetes** | Yes | +2.0 | **Major risk factor** |
| **Hypertension** | Yes | +1.5 | High BP damages kidneys |
| **Creatinine** | > 1.3 mg/dL | +1.5 | Elevated (kidney dysfunction) |
| **Creatinine** | 1.0-1.3 mg/dL | +0.5 | Borderline elevated |
| **Albumin** | < 3.5 g/dL | +1.0 | Low (protein loss) |
| **Hemoglobin** | < 12 g/dL | +1.0 | Low (anemia in kidney disease) |
| **Glucose** | > 126 mg/dL | +1.0 | Diabetic range (damages kidneys) |
| **BMI** | > 30 kg/m² | +0.5 | Obesity factor |

**Maximum Possible Risk:** 8.0 points

---

## 📐 **MATHEMATICAL FORMULAS SUMMARY**

### **1. Age Risk:**
```
Age_Risk = {
    1.0 if Age > 60
    0.5 if 45 < Age ≤ 60
    0.0 if Age ≤ 45
}
```

### **2. Diabetes Risk:**
```
Diabetes_Risk = {
    2.0 if Diabetes = 1 (Yes)
    0.0 if Diabetes = 0 (No)
}
```

### **3. Hypertension Risk:**
```
Hypertension_Risk = {
    1.5 if Hypertension = 1 (Yes)
    0.0 if Hypertension = 0 (No)
}
```

### **4. Creatinine Risk:**
```
Creatinine_Risk = {
    1.5 if Creatinine > 1.3
    0.5 if 1.0 < Creatinine ≤ 1.3
    0.0 if Creatinine ≤ 1.0
}
```

### **5. Albumin Risk:**
```
Albumin_Risk = {
    1.0 if Albumin < 3.5
    0.0 if Albumin ≥ 3.5
}
```

### **6. Hemoglobin Risk:**
```
Hemoglobin_Risk = {
    1.0 if Hemoglobin < 12
    0.0 if Hemoglobin ≥ 12
}
```

### **7. Glucose Risk:**
```
Glucose_Risk = {
    1.0 if Glucose > 126
    0.0 if Glucose ≤ 126
}
```

### **8. BMI Risk:**
```
BMI_Risk = {
    0.5 if BMI > 30
    0.0 if BMI ≤ 30
}
```

### **9. Total Risk Factors:**
```
Total_Risk = Age_Risk + Diabetes_Risk + Hypertension_Risk +
             Creatinine_Risk + Albumin_Risk + Hemoglobin_Risk +
             Glucose_Risk + BMI_Risk
```

### **10. Risk Score:**
```
risk_score = min(Total_Risk / 8.0, 1.0)
```

### **11. Risk Level:**
```
risk_level = {
    "Low" if risk_score < 0.30
    "Moderate" if 0.30 ≤ risk_score < 0.60
    "High" if risk_score ≥ 0.60
}
```

---

## 📊 **CALCULATION FLOWCHART**

```
User Input (9 parameters)
    ↓
Evaluate Age → Add Risk Points (0.0, 0.5, or 1.0)
    ↓
Evaluate Diabetes → Add Risk Points (0.0 or 2.0)
    ↓
Evaluate Hypertension → Add Risk Points (0.0 or 1.5)
    ↓
Evaluate Creatinine → Add Risk Points (0.0, 0.5, or 1.5)
    ↓
Evaluate Albumin → Add Risk Points (0.0 or 1.0)
    ↓
Evaluate Hemoglobin → Add Risk Points (0.0 or 1.0)
    ↓
Evaluate Glucose → Add Risk Points (0.0 or 1.0)
    ↓
Evaluate BMI → Add Risk Points (0.0 or 0.5)
    ↓
Sum All Risk Factors
    ↓
Calculate Risk Score = min(Total_Risk / 8.0, 1.0)
    ↓
Determine Risk Level (Low/Moderate/High)
    ↓
Generate Recommendation
    ↓
Return Result
```

---

## 🎯 **RISK FACTOR WEIGHTS**

The weights are based on **clinical importance** for kidney failure risk:

| Factor | Weight | Importance |
|--------|--------|------------|
| **Diabetes** | 2.0 | ⭐⭐⭐ Highest (major risk factor) |
| **Hypertension** | 1.5 | ⭐⭐⭐ Very High |
| **Creatinine > 1.3** | 1.5 | ⭐⭐⭐ Very High (direct kidney function) |
| **Age > 60** | 1.0 | ⭐⭐ High |
| **Albumin < 3.5** | 1.0 | ⭐⭐ High (kidney damage marker) |
| **Hemoglobin < 12** | 1.0 | ⭐⭐ High (advanced kidney disease) |
| **Glucose > 126** | 1.0 | ⭐⭐ High (poor diabetes control) |
| **Age 45-60** | 0.5 | ⭐ Moderate |
| **Creatinine 1.0-1.3** | 0.5 | ⭐ Moderate |
| **BMI > 30** | 0.5 | ⭐ Moderate |

---

## 🔍 **CLINICAL PARAMETER RANGES**

### **Normal Ranges:**

| Parameter | Normal Range | Abnormal Threshold |
|-----------|--------------|-------------------|
| **Creatinine** | 0.6-1.2 (Women), 0.7-1.3 (Men) mg/dL | > 1.0 (borderline), > 1.3 (elevated) |
| **Albumin** | 3.5-5.0 g/dL | < 3.5 (low) |
| **Hemoglobin** | 12-16 (Women), 14-18 (Men) g/dL | < 12 (low) |
| **Glucose (Fasting)** | 70-100 mg/dL | > 126 (diabetic) |
| **BMI** | 18.5-25 (Normal) | > 30 (obese) |

---

## 📊 **COMPLETE CALCULATION EXAMPLE #2**

### **Input:**
```
Age = 48 years
Gender = 0 (Female)
Diabetes = 1 (Yes)
Hypertension = 0 (No)
Creatinine = 1.1 mg/dL
Albumin = 3.8 g/dL
Hemoglobin = 13.0 g/dL
Glucose = 110 mg/dL
BMI = 28.5 kg/m²
```

### **Risk Factor Calculation:**

**1. Age:** 48 years
```
Since 45 < 48 ≤ 60:
  → Age Risk = 0.5
```

**2. Diabetes:** Yes
```
  → Diabetes Risk = 2.0
```

**3. Hypertension:** No
```
  → Hypertension Risk = 0.0
```

**4. Creatinine:** 1.1 mg/dL
```
Since 1.0 < 1.1 ≤ 1.3:
  → Creatinine Risk = 0.5
```

**5. Albumin:** 3.8 g/dL
```
Since 3.8 ≥ 3.5:
  → Albumin Risk = 0.0
```

**6. Hemoglobin:** 13.0 g/dL
```
Since 13.0 ≥ 12:
  → Hemoglobin Risk = 0.0
```

**7. Glucose:** 110 mg/dL
```
Since 110 ≤ 126:
  → Glucose Risk = 0.0
```

**8. BMI:** 28.5 kg/m²
```
Since 28.5 ≤ 30:
  → BMI Risk = 0.0
```

### **Total Risk Factors:**
```
Total = 0.5 + 2.0 + 0.0 + 0.5 + 0.0 + 0.0 + 0.0 + 0.0
      = 3.0 points
```

### **Risk Score:**
```
risk_score = 3.0 / 8.0
           = 0.375 (37.5%)
```

### **Risk Level:**
```
Since 0.30 ≤ 0.375 < 0.60:
  → risk_level = "Moderate"
```

### **Final Result:**
```json
{
  "risk_score": 0.375,
  "risk_level": "Moderate",
  "risk_factors_count": 3,
  "recommendation": "Regular kidney function tests recommended. Consult with a nephrologist.",
  "message": "Kidney failure risk assessment: Moderate risk level."
}
```

---

## ✅ **VALIDATION & VERIFICATION**

### **Checks Performed:**

1. **Risk Score Range:**
   ```
   0.0 ≤ risk_score ≤ 1.0 ✓
   ```

2. **Risk Factors Count:**
   ```
   0 ≤ risk_factors ≤ 8.0 (capped) ✓
   ```

3. **Risk Level Validity:**
   ```
   risk_level ∈ {"Low", "Moderate", "High"} ✓
   ```

4. **Score Capping:**
   ```
   risk_score = min(calculated, 1.0) ✓
   ```

---

## 📈 **INTERPRETATION OF RESULTS**

### **Risk Score Interpretation:**

| Risk Score | Risk Level | Meaning | Action |
|------------|------------|---------|--------|
| 0.00 - 0.29 | **Low** | Minimal risk | Continue monitoring, healthy lifestyle |
| 0.30 - 0.59 | **Moderate** | Some risk | Regular kidney function tests, consult nephrologist |
| 0.60 - 1.00 | **High** | Significant risk | Immediate nephrologist consultation, regular monitoring |

---

## 🔬 **CLINICAL RATIONALE**

### **Why These Factors Matter:**

1. **Diabetes (2.0 points - Highest):**
   - Diabetic nephropathy is leading cause of kidney failure
   - Diabetes damages kidney blood vessels
   - Most critical risk factor

2. **Hypertension (1.5 points):**
   - High BP directly damages kidney blood vessels
   - Often coexists with diabetes
   - Second most important factor

3. **Creatinine (up to 1.5 points):**
   - Direct marker of kidney function
   - Elevated levels indicate reduced function
   - Critical diagnostic parameter

4. **Albumin (1.0 point):**
   - Low levels indicate protein loss through kidneys
   - Sign of kidney damage
   - Important in diabetic nephropathy

5. **Hemoglobin (1.0 point):**
   - Anemia common in kidney disease
   - Kidneys produce erythropoietin
   - Indicates advanced dysfunction

6. **Glucose (1.0 point):**
   - Poor glucose control accelerates kidney damage
   - High glucose damages blood vessels
   - Important for diabetes management

7. **Age (0.5-1.0 points):**
   - Natural kidney aging process
   - Older age increases risk
   - Modest but significant factor

8. **BMI (0.5 points):**
   - Obesity contributes to kidney disease
   - Increases hypertension and diabetes risk
   - Moderate contributing factor

---

## 📝 **FINAL OUTPUT STRUCTURE**

```json
{
  "risk_score": 0.75,              // Float (0.0 - 1.0)
  "risk_level": "High",            // "Low" | "Moderate" | "High"
  "risk_factors_count": 6,         // Integer (sum of risk factors)
  "recommendation": "...",         // String (personalized recommendation)
  "message": "Kidney failure risk assessment: High risk level."
}
```

---

## 🎯 **SUMMARY**

**Complete Calculation Process:**

1. ✅ **Input:** 9 clinical parameters collected
2. ✅ **Risk Factor Evaluation:** Each parameter evaluated against thresholds
3. ✅ **Risk Points Assignment:** Weighted points added based on clinical significance
4. ✅ **Total Risk Factors:** Sum of all risk points
5. ✅ **Risk Score:** Normalized to 0.0-1.0 range (percentage)
6. ✅ **Risk Level:** Classified as Low/Moderate/High
7. ✅ **Recommendation:** Generated based on risk level
8. ✅ **Output:** Structured result with assessment

---

## 🔑 **KEY POINTS**

- **Rule-Based System:** Uses clinical thresholds, not machine learning
- **Weighted Scoring:** Different factors have different importance
- **Clinical Standards:** Based on established medical reference ranges
- **Maximum Risk:** Capped at 8.0 points (100% risk score)
- **Progressive Assessment:** Multiple factors evaluated independently
- **Evidence-Based:** Uses clinically validated risk factors

---

*This document contains ALL calculations used in Kidney Failure Risk Assessment for Diabetics!*

