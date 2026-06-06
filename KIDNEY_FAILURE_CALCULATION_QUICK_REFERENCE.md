# 🫘 Kidney Failure Risk - Quick Calculation Reference

## 🔢 **Calculation Steps**

### **1. Input Parameters (9)**
```
Age, Gender, Diabetes, Hypertension, Creatinine,
Albumin, Hemoglobin, Glucose, BMI
```

### **2. Risk Factor Evaluation**
Each parameter is evaluated and assigned risk points:

| Factor | Condition | Points |
|--------|-----------|--------|
| **Age** | > 60 years | +1.0 |
| **Age** | 45-60 years | +0.5 |
| **Diabetes** | Yes | +2.0 ⭐ Highest |
| **Hypertension** | Yes | +1.5 |
| **Creatinine** | > 1.3 mg/dL | +1.5 |
| **Creatinine** | 1.0-1.3 mg/dL | +0.5 |
| **Albumin** | < 3.5 g/dL | +1.0 |
| **Hemoglobin** | < 12 g/dL | +1.0 |
| **Glucose** | > 126 mg/dL | +1.0 |
| **BMI** | > 30 kg/m² | +0.5 |

### **3. Total Risk Factors**
```
Total = Sum of all risk points
Max = 8.0 points
```

### **4. Risk Score**
```
risk_score = min(Total_Risk / 8.0, 1.0)
Range: 0.0 to 1.0 (0% to 100%)
```

### **5. Risk Level**
```
"Low" if risk_score < 0.30 (0-29%)
"Moderate" if 0.30-0.59 (30-59%)
"High" if risk_score ≥ 0.60 (60-100%)
```

---

## 📊 **Complete Example**

**Input:**
```
Age: 55, Diabetes: Yes, Hypertension: Yes
Creatinine: 1.5, Albumin: 3.2, Hemoglobin: 11.5
Glucose: 180, BMI: 32.5
```

**Calculations:**
```
Age: 0.5 (45-60 years)
Diabetes: 2.0 (Yes)
Hypertension: 1.5 (Yes)
Creatinine: 1.5 (> 1.3)
Albumin: 1.0 (< 3.5)
Hemoglobin: 1.0 (< 12)
Glucose: 1.0 (> 126)
BMI: 0.5 (> 30)

Total Risk = 9.0 points
Risk Score = min(9.0/8.0, 1.0) = 1.0 (100%)
Risk Level = "High" (100% ≥ 60%)
```

**Output:**
```
Risk Score: 100%
Risk Level: "High"
Recommendation: Immediate nephrologist consultation
```

---

## 🎯 **Key Formulas**

1. **Risk Factor Sum:**
   ```
   Total = Age + Diabetes + Hypertension + Creatinine + 
           Albumin + Hemoglobin + Glucose + BMI
   ```

2. **Risk Score:**
   ```
   risk_score = min(Total / 8.0, 1.0)
   ```

3. **Risk Level:**
   ```
   Level = {
     "Low" if < 0.30
     "Moderate" if 0.30-0.59
     "High" if ≥ 0.60
   }
   ```

---

## 🔑 **Important Points**

- **Maximum Risk:** 8.0 points = 100% risk score
- **Highest Weight:** Diabetes (2.0 points)
- **Rule-Based:** Uses clinical thresholds, not ML model
- **9 Parameters:** Evaluated independently
- **Weighted Scoring:** Based on clinical importance

---

*See KIDNEY_FAILURE_RISK_CALCULATION_DETAILS.md for complete documentation.*

