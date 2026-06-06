# 📐 Quick Reference: Calculation Formulas

## 🧠 **BRAIN TUMOR PREDICTION**

### **Image Preprocessing**
```
1. Grayscale: Gray = (R + G + B) / 3
2. Resize: 128×128 (LANCZOS interpolation)
3. Normalize: Pixel / 255.0 → [0, 1]
4. Convert to RGB: Repeat grayscale 3 times
```

### **Prediction Calculations**
```
Model Output: raw value (logit)

Apply Sigmoid:
  P_tumor = 1 / (1 + e^(-raw))

Calibrate:
  P_tumor = min(max(P_tumor, 0.02), 0.98)

Complement:
  P_no_tumor = 1 - P_tumor

Decision:
  Label = "tumor" if P_tumor > P_no_tumor else "no_tumor"
  Confidence = max(P_tumor, P_no_tumor)

Confidence Level:
  "high" if ≥ 0.80
  "medium" if 0.70-0.79
  "low" if < 0.70
```

### **Example**
```
Input: MRI image → Preprocessed (1, 128, 128, 3)
Model output: raw = 1.8
Sigmoid: P_tumor = 1/(1+e^(-1.8)) = 0.858 (85.8%)
Result: "tumor" with 85.8% confidence (HIGH)
```

---

## 💉 **DIABETES PREDICTION**

### **Feature Preprocessing**
```
Standardization (Z-Score):
  Z = (X - μ) / σ

Where:
  X = original feature value
  μ = mean from training data
  σ = standard deviation from training data
```

### **Prediction Calculations**
```
Random Forest (100 trees):
  Each tree votes: 0 or 1

Voting:
  Prediction = Majority(votes)

Probability:
  P_diabetic = votes_diabetic / 100
  P_not_diabetic = votes_not / 100

Risk Score:
  risk_score = P_diabetic

Risk Level:
  "Low" if < 0.30
  "Moderate" if 0.30-0.59
  "High" if ≥ 0.60

Confidence:
  confidence = max(P_diabetic, P_not_diabetic)
```

### **Example**
```
Input: [Pregnancies=2, Glucose=140, BP=72, ...]
Standardized: Z-scores for all 8 features
Random Forest: 65 trees vote "diabetic", 35 vote "not"
Probability: P_diabetic = 65/100 = 0.65 (65%)
Risk Level: "High" (0.65 ≥ 0.60)
Result: "diabetic" with 65% confidence
```

---

## 📊 **KEY FORMULAS**

### **Sigmoid Function**
```
σ(x) = 1 / (1 + e^(-x))
```

### **Z-Score Standardization**
```
Z = (X - μ) / σ
```

### **Probability from Voting**
```
P = votes_for_class / total_votes
```

### **Complementary Probability**
```
P_B = 1 - P_A
```

---

*See CALCULATION_DETAILS.md for complete documentation.*

