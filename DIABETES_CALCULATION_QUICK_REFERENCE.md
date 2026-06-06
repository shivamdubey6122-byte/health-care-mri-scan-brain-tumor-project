# 💉 Diabetes Risk Prediction - Quick Calculation Reference

## 🔢 **Calculation Steps**

### **1. Input Features (8)**
```
Pregnancies, Glucose, BloodPressure, SkinThickness,
Insulin, BMI, DiabetesPedigreeFunction, Age
```

### **2. Standardization (Z-Score)**
```
Z = (X - μ) / σ

Normalizes all features to same scale
```

### **3. Random Forest (100 Trees)**
```
Each tree votes: 0 (No) or 1 (Yes)
Count votes from all 100 trees
```

### **4. Probability Calculation**
```
P(diabetic) = votes_diabetic / 100
P(not_diabetic) = votes_not_diabetic / 100
```

### **5. Risk Score**
```
risk_score = P(diabetic)

Range: 0.0 to 1.0 (0% to 100%)
```

### **6. Risk Level**
```
"Low" if risk_score < 0.30 (0-29%)
"Moderate" if 0.30-0.59 (30-59%)
"High" if risk_score ≥ 0.60 (60-100%)
```

### **7. Confidence**
```
confidence = max(P(diabetic), P(not_diabetic))
```

---

## 📊 **Complete Example**

**Input:**
- Glucose: 140 mg/dL
- BMI: 33.6 kg/m²
- Age: 50 years
- (+ 5 other features)

**Calculations:**
```
1. Standardize features (Z-score)
2. 100 trees vote → 65 vote "Diabetic", 35 vote "Not Diabetic"
3. Probability: P(diabetic) = 65/100 = 0.65 (65%)
4. Risk Score: 0.65 (65%)
5. Risk Level: "High" (0.65 ≥ 0.60)
6. Confidence: 0.65 (65%)
```

**Output:**
```
Prediction: "diabetic"
Risk Score: 65%
Risk Level: "High"
Recommendation: Consult healthcare provider
```

---

## 🎯 **Key Formulas**

1. **Standardization:** `Z = (X - μ) / σ`
2. **Probability:** `P = votes / total_trees`
3. **Risk Score:** `risk = P(diabetic)`
4. **Confidence:** `confidence = max(probabilities)`

---

*See DIABETES_RISK_CALCULATION_DETAILS.md for complete documentation.*

