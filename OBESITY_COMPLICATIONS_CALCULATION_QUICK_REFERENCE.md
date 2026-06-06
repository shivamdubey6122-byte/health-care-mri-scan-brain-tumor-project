# 🏋️ Obesity Complications Risk - Quick Calculation Reference

## 🔢 **Calculation Steps**

### **1. Calculate BMI**
```
height_m = Height (cm) / 100
BMI = Weight (kg) / (height_m)²
```

### **2. Risk Factor Evaluation**
Each parameter is evaluated and assigned risk points:

| Factor | Condition | Points |
|--------|-----------|--------|
| **BMI** | ≥ 40 (Class III) | +3.0 ⭐ Highest |
| **BMI** | 35-40 (Class II) | +2.5 |
| **BMI** | 30-35 (Class I) | +2.0 |
| **BMI** | 25-30 (Overweight) | +1.0 |
| **Waist** | > 102cm (Men) or > 88cm (Women) | +1.5 |
| **Activity** | Low (0) | +1.0 |
| **Activity** | Moderate (1) | +0.5 |
| **Family History** | Yes | +0.5 |
| **Age** | > 50 years | +0.5 |

### **3. Total Risk Factors**
```
Total = Sum of all risk points
Max = 6.0 points (for normalization)
```

### **4. Risk Score**
```
risk_score = min(Total_Risk / 6.0, 1.0)
Range: 0.0 to 1.0 (0% to 100%)
```

### **5. Potential Complications**
```
> 40%: Cardiovascular Disease
> 50%: Type 2 Diabetes, Hypertension, Joint Problems
> 60%: Sleep Apnea
```

### **6. Risk Level**
```
"Low" if risk_score < 0.30 (0-29%)
"Moderate" if 0.30-0.59 (30-59%)
"High" if risk_score ≥ 0.60 (60-100%)
```

---

## 📊 **Complete Example**

**Input:**
```
Height: 175 cm, Weight: 95 kg
Waist: 105 cm, Age: 45, Gender: Male
Activity: Low, Family History: Yes
```

**Calculations:**
```
1. BMI = 95 / (1.75)² = 31.02 kg/m²
2. BMI Risk = 2.0 (Class I: 30-35)
3. Waist Risk = 1.5 (105 > 102)
4. Activity Risk = 1.0 (Low)
5. Family Risk = 0.5 (Yes)
6. Age Risk = 0.0 (45 ≤ 50)

Total Risk = 5.0 points
Risk Score = 5.0/6.0 = 0.833 (83.3%)
Risk Level = "High" (83.3% ≥ 60%)
```

**Complications:**
```
✓ Type 2 Diabetes (> 50%)
✓ Cardiovascular Disease (> 40%)
✓ Hypertension (> 50%)
✓ Sleep Apnea (> 60%)
✓ Joint Problems (> 50%)
```

**Output:**
```
BMI: 31.02 (Class I Obesity)
Risk Score: 83.3%
Risk Level: "High"
5 Potential Complications Identified
```

---

## 🎯 **Key Formulas**

1. **BMI:** `BMI = Weight / (Height/100)²`
2. **Risk Score:** `risk_score = min(Total / 6.0, 1.0)`
3. **Risk Level:** `"Low"/"Moderate"/"High"` based on thresholds

---

## 🔑 **Important Points**

- **BMI Classification:** Primary risk factor (0.0-3.0 points)
- **Maximum Risk:** 6.0 points = 100% risk score
- **Rule-Based:** Uses clinical thresholds
- **7 Parameters:** Height, Weight, Waist, Age, Gender, Activity, Family
- **Complications:** Identified based on risk score thresholds

---

*See OBESITY_COMPLICATIONS_RISK_CALCULATION_DETAILS.md for complete documentation.*

