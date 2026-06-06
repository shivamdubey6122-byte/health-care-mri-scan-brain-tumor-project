# 📊 Full Calculation Details: Diabetes & Brain Tumor Predictions

This document provides **complete mathematical and algorithmic details** for all calculations used in the diabetes and brain tumor prediction systems.

---

## 🧠 **BRAIN TUMOR PREDICTION CALCULATIONS**

### **1. Image Preprocessing Calculations**

#### **Step 1: Image Loading**
```python
# Input: Image file (JPG, PNG, DICOM, or NIfTI)
# Output: NumPy array

# For standard images (JPG/PNG):
arr = Image.open(io.BytesIO(file_bytes))
arr = np.array(arr.convert("RGB"))  # Shape: (H, W, 3)

# For DICOM:
arr = pydicom.dcmread(io.BytesIO(file_bytes)).pixel_array  # Shape: (H, W) or (H, W, D)
arr = pick_middle_slice(arr)  # If 3D, extract middle slice

# For NIfTI:
arr = nibabel.load(file_path).get_fdata()  # Shape: (H, W, D)
arr = pick_middle_slice(arr)  # Extract middle slice
```

**Middle Slice Calculation:**
```python
def pick_middle_slice(volume):
    if volume.ndim == 2:
        return volume  # Already 2D
    
    h, w, d = volume.shape
    if d >= h and d >= w:
        return volume[:, :, d // 2]  # Middle slice along depth
    return volume[:, w // 2, :]  # Middle slice along width
```

#### **Step 2: Grayscale Conversion**
```python
# Formula: Convert RGB to grayscale by averaging channels
# Input: RGB array (H, W, 3)
# Output: Grayscale array (H, W)

if arr.ndim == 3 and arr.shape[-1] == 3:
    # Average across color channels
    arr_grayscale = arr.mean(axis=-1, keepdims=False)
    # Equivalent to: (R + G + B) / 3 for each pixel
```

**Mathematical Formula:**
```
Grayscale_value = (R + G + B) / 3

For each pixel (i, j):
    gray[i, j] = (arr[i, j, 0] + arr[i, j, 1] + arr[i, j, 2]) / 3
```

#### **Step 3: Resizing**
```python
# Resize to 128×128 using PIL LANCZOS interpolation
# Formula: High-quality resampling algorithm

arr_uint8 = (arr * 255.0).astype(np.uint8)  # Convert to uint8 for PIL
img_pil = Image.fromarray(arr_uint8, mode='L')
img_resized = img_pil.resize((128, 128), Image.LANCZOS)

# Convert back to float
arr = np.array(img_resized, dtype=np.float32) / 255.0
```

**LANCZOS Resampling:**
- Uses a high-quality resampling filter
- Maintains image quality better than bilinear
- Formula involves weighted average of nearby pixels using sinc function

#### **Step 4: Normalization**
```python
# Normalize pixel values to [0, 1] range
# Input: Pixel values [0, 255]
# Output: Normalized values [0, 1]

arr_normalized = arr / 255.0

# Verification:
assert 0.0 <= arr_normalized.min() and arr_normalized.max() <= 1.0
```

**Mathematical Formula:**
```
Normalized_value = Original_value / 255.0

For each pixel:
    normalized[i, j] = arr[i, j] / 255.0
```

#### **Step 5: Channel Dimension Addition**
```python
# Add channel dimension for grayscale
# Input: (128, 128)
# Output: (128, 128, 1)

arr = np.expand_dims(arr, axis=-1)
# Shape: (128, 128, 1)
```

#### **Step 6: Convert to RGB (for MobileNetV2)**
```python
# MobileNetV2 expects RGB input (3 channels)
# Repeat grayscale channel 3 times
# Input: (128, 128, 1)
# Output: (128, 128, 3)

arr_rgb = np.concatenate([arr, arr, arr], axis=-1)
# Equivalent to: arr_rgb[:, :, 0] = arr[:, :, 0]
#                arr_rgb[:, :, 1] = arr[:, :, 0]
#                arr_rgb[:, :, 2] = arr[:, :, 0]
```

#### **Step 7: Batch Dimension Addition**
```python
# Add batch dimension for model input
# Input: (128, 128, 3)
# Output: (1, 128, 128, 3)

batch = np.expand_dims(arr_rgb, axis=0)
# Final shape: (1, 128, 128, 3)
```

**Complete Preprocessing Formula:**
```
1. Load image → Array (H, W, 3) or (H, W)
2. Convert to grayscale: gray = mean(R, G, B)
3. Resize: resized = resize(gray, 128×128)
4. Normalize: normalized = resized / 255.0
5. Add channel: arr = expand_dims(normalized, axis=-1) → (128, 128, 1)
6. Convert to RGB: rgb = concatenate([arr, arr, arr], axis=-1) → (128, 128, 3)
7. Add batch: batch = expand_dims(rgb, axis=0) → (1, 128, 128, 3)
```

---

### **2. Model Prediction Calculations**

#### **Model Forward Pass**
```python
# Input: Preprocessed batch (1, 128, 128, 3)
# Output: Raw predictions

preds = model.predict(batch, verbose=0)
# Output shape: (1, 1) for sigmoid or (1, 2) for softmax
```

**Model Architecture Flow:**
```
Input (1, 128, 128, 3)
  ↓
MobileNetV2 Base (pretrained on ImageNet)
  - Feature extraction layers
  - Output: Feature vector (1, 1280)
  ↓
Dense(512) + BatchNorm + Dropout(0.5)
  ↓
Dense(256) + BatchNorm + Dropout(0.4)
  ↓
Dense(128) + BatchNorm + Dropout(0.3)
  ↓
Dense(1) + Sigmoid
  ↓
Output: Single probability value [0, 1]
```

---

### **3. Output Processing Calculations**

#### **Case A: Sigmoid Output (Single Value)**

**Step 1: Extract Raw Value**
```python
raw = float(preds.flatten()[0])
# Example: raw = 2.5
```

**Step 2: Apply Sigmoid (if needed)**
```python
# Check if raw value is logit or probability
if raw < -10 or raw > 10:
    # Raw logits - apply sigmoid
    prob_tumor_raw = 1.0 / (1.0 + np.exp(-raw))
else:
    # Already probability - clip to [0, 1]
    prob_tumor_raw = np.clip(raw, 0.0, 1.0)
```

**Sigmoid Function Formula:**
```
σ(x) = 1 / (1 + e^(-x))

Where:
  x = raw logit value
  e = Euler's number (≈ 2.71828)

Example:
  If raw = 2.5:
    prob_tumor = 1 / (1 + e^(-2.5))
               = 1 / (1 + 0.082)
               = 1 / 1.082
               = 0.924 (92.4%)
```

**Step 3: Probability Calibration**
```python
def calibrate_probability(prob, min_prob=0.01, max_prob=0.99):
    # Clamp to reasonable range
    prob = np.clip(prob, min_prob, max_prob)
    
    # Cap extreme values
    if prob > 0.98:
        prob = 0.98  # Maximum 98%
    elif prob < 0.02:
        prob = 0.02  # Minimum 2%
    
    return float(prob)
```

**Calibration Formula:**
```
prob_calibrated = min(max(prob_raw, 0.01), 0.99)

If prob_calibrated > 0.98:
    prob_calibrated = 0.98
Else if prob_calibrated < 0.02:
    prob_calibrated = 0.02
```

**Step 4: Calculate Complementary Probability**
```python
prob_tumor = calibrate_probability(prob_tumor_raw)
prob_no_tumor = 1.0 - prob_tumor
```

**Formula:**
```
prob_no_tumor = 1 - prob_tumor

Example:
  If prob_tumor = 0.85:
    prob_no_tumor = 1 - 0.85 = 0.15 (15%)
```

**Step 5: Determine Label**
```python
if prob_tumor > prob_no_tumor:
    label = "tumor"
    confidence = prob_tumor
else:
    label = "no_tumor"
    confidence = prob_no_tumor
```

**Decision Formula:**
```
label = {
    "tumor" if prob_tumor > prob_no_tumor
    "no_tumor" otherwise
}

confidence = max(prob_tumor, prob_no_tumor)
```

**Step 6: Calculate Confidence Level**
```python
if confidence >= 0.80:
    confidence_level = "high"
    uncertainty = False
elif confidence >= 0.70:
    confidence_level = "medium"
    uncertainty = False
else:
    confidence_level = "low"
    uncertainty = True
```

**Confidence Level Formula:**
```
confidence_level = {
    "high" if confidence ≥ 0.80
    "medium" if 0.70 ≤ confidence < 0.80
    "low" if confidence < 0.70
}

uncertainty = (confidence < 0.70)
```

---

#### **Case B: Softmax Output (Two Values)**

**Step 1: Extract Raw Probabilities**
```python
p_no_raw = float(preds[0, 0])  # No tumor probability
p_tumor_raw = float(preds[0, 1])  # Tumor probability
```

**Step 2: Calibrate Both Probabilities**
```python
p_no = calibrate_probability(p_no_raw)
p_tumor = calibrate_probability(p_tumor_raw)
```

**Step 3: Renormalize to Sum to 1.0**
```python
total = p_no + p_tumor
p_no = p_no / total
p_tumor = p_tumor / total
```

**Renormalization Formula:**
```
total = p_no + p_tumor

p_no_normalized = p_no / total
p_tumor_normalized = p_tumor / total

Ensures: p_no_normalized + p_tumor_normalized = 1.0

Example:
  If p_no = 0.48 and p_tumor = 0.50:
    total = 0.98
    p_no = 0.48 / 0.98 = 0.49 (49%)
    p_tumor = 0.50 / 0.98 = 0.51 (51%)
    Sum = 1.0 ✓
```

**Step 4: Determine Label and Confidence** (Same as Sigmoid case)

---

### **4. Complete Brain Tumor Calculation Example**

**Input:** Brain MRI image (256×256 RGB)

**Step-by-Step Calculation:**

1. **Load Image:**
   ```
   Input shape: (256, 256, 3)
   ```

2. **Convert to Grayscale:**
   ```
   For pixel (100, 100):
     R = 120, G = 118, B = 122
     Gray = (120 + 118 + 122) / 3 = 120
   Output shape: (256, 256)
   ```

3. **Resize:**
   ```
   Input: (256, 256) → Output: (128, 128)
   Using LANCZOS interpolation
   ```

4. **Normalize:**
   ```
   For pixel (50, 50) with value 120:
     Normalized = 120 / 255.0 = 0.471
   Output range: [0.0, 1.0]
   ```

5. **Add Channels:**
   ```
   Input: (128, 128) → Output: (128, 128, 1)
   Then: (128, 128, 1) → (128, 128, 3)
   ```

6. **Model Prediction:**
   ```
   Input: (1, 128, 128, 3)
   Through MobileNetV2 + Dense layers
   Output: raw = 1.8
   ```

7. **Apply Sigmoid:**
   ```
   prob_tumor = 1 / (1 + e^(-1.8))
               = 1 / (1 + 0.165)
               = 1 / 1.165
               = 0.858 (85.8%)
   ```

8. **Calibrate:**
   ```
   prob_tumor = 0.858 (within [0.02, 0.98], no change)
   ```

9. **Calculate Complementary:**
   ```
   prob_no_tumor = 1 - 0.858 = 0.142 (14.2%)
   ```

10. **Determine Result:**
    ```
    prob_tumor (0.858) > prob_no_tumor (0.142)
    → label = "tumor"
    → confidence = 0.858
    → confidence_level = "high" (0.858 ≥ 0.80)
    → uncertainty = False
    ```

**Final Output:**
```json
{
  "label": "tumor",
  "confidence": 0.858,
  "confidence_level": "high",
  "prob_tumor": 0.858,
  "prob_no_tumor": 0.142,
  "uncertainty": false
}
```

---

## 💉 **DIABETES PREDICTION CALCULATIONS**

### **1. Feature Preprocessing Calculations**

#### **Step 1: Feature Extraction**
```python
# Extract 8 features from input
features = [
    Pregnancies,           # Integer (0-18)
    Glucose,               # Integer (50-200 mg/dL)
    BloodPressure,         # Integer (40-120 mmHg)
    SkinThickness,         # Integer (0-100 mm)
    Insulin,               # Integer (0-850 μU/mL)
    BMI,                   # Float (15.0-50.0 kg/m²)
    DiabetesPedigreeFunction,  # Float (0.08-2.5)
    Age                    # Integer (20-85 years)
]

# Convert to numpy array
X = np.array([features])  # Shape: (1, 8)
```

**Feature Array Example:**
```
Input:
  Pregnancies = 2
  Glucose = 140
  BloodPressure = 72
  SkinThickness = 35
  Insulin = 120
  BMI = 33.6
  DiabetesPedigreeFunction = 0.627
  Age = 50

Features array:
  X = [[2, 140, 72, 35, 120, 33.6, 0.627, 50]]
```

#### **Step 2: Standardization (Z-Score Normalization)**

**StandardScaler Formula:**
```
For each feature i:
  mean_i = mean of feature i across training data
  std_i = standard deviation of feature i across training data
  
  scaled_value = (original_value - mean_i) / std_i
```

**Mathematical Formula:**
```
Z = (X - μ) / σ

Where:
  X = original feature value
  μ = mean of the feature (from training data)
  σ = standard deviation of the feature (from training data)
  Z = standardized (z-score) value
```

**Example Calculation:**
```python
# Training data statistics (example):
mean_glucose = 120.0
std_glucose = 32.0

# Input glucose = 140
scaled_glucose = (140 - 120.0) / 32.0
                = 20 / 32.0
                = 0.625
```

**Complete Standardization:**
```python
# StandardScaler fits on training data:
scaler = StandardScaler()
scaler.fit(X_train)  # Calculate mean and std for each feature

# Mean vector: [μ₁, μ₂, ..., μ₈]
# Std vector: [σ₁, σ₂, ..., σ₈]

# Transform input:
X_scaled = (X - mean_vector) / std_vector

# For each feature:
X_scaled[i] = (X[i] - μ[i]) / σ[i]
```

**Scaled Features Example:**
```
Original:  [2, 140, 72, 35, 120, 33.6, 0.627, 50]
Means:     [3.8, 120.0, 69.1, 20.5, 79.8, 32.0, 0.472, 33.2]
Stds:      [3.4, 32.0, 19.4, 16.0, 115.2, 7.9, 0.331, 11.8]

Scaled:    [?, 0.625, ?, ?, ?, ?, ?, ?]
          = [calculated for each feature]
```

---

### **2. Random Forest Prediction Calculations**

#### **Random Forest Algorithm**

**Step 1: Individual Tree Predictions**
```
Random Forest contains 100 decision trees
Each tree makes an independent prediction:

Tree 1 → Prediction: 0 (not diabetic)
Tree 2 → Prediction: 1 (diabetic)
Tree 3 → Prediction: 0
...
Tree 100 → Prediction: 1
```

**Step 2: Majority Voting**
```python
# Count votes
votes_0 = count(predictions == 0)  # Not diabetic
votes_1 = count(predictions == 1)  # Diabetic

# Example:
votes_0 = 35
votes_1 = 65

# Final prediction = majority class
prediction = 1 if votes_1 > votes_0 else 0
```

**Voting Formula:**
```
prediction = {
    1 if Σ(votes for diabetic) > Σ(votes for not diabetic)
    0 otherwise
}

Example:
  votes_diabetic = 65
  votes_not_diabetic = 35
  → prediction = 1 (diabetic)
```

**Step 3: Probability Calculation**
```python
# Probability = proportion of trees voting for each class
prob_diabetic = votes_1 / total_trees
prob_not_diabetic = votes_0 / total_trees
```

**Probability Formula:**
```
prob_diabetic = votes_1 / n_trees
prob_not_diabetic = votes_0 / n_trees

Where:
  n_trees = 100 (number of trees in forest)
  prob_diabetic + prob_not_diabetic = 1.0
```

**Example:**
```
votes_1 = 65 (trees predicting diabetic)
votes_0 = 35 (trees predicting not diabetic)
n_trees = 100

prob_diabetic = 65 / 100 = 0.65 (65%)
prob_not_diabetic = 35 / 100 = 0.35 (35%)
```

---

### **3. Risk Score Calculation**

#### **Step 1: Extract Probability**
```python
# Get probability of diabetic class
probability = model.predict_proba(X_scaled)[0]
# Output: [prob_not_diabetic, prob_diabetic]

risk_score = probability[1]  # Probability of being diabetic
```

**Risk Score Formula:**
```
risk_score = P(diabetic | features)

Example:
  probability = [0.35, 0.65]
  risk_score = 0.65 (65% risk)
```

#### **Step 2: Risk Level Classification**
```python
if risk_score < 0.3:
    risk_level = "Low"
elif risk_score < 0.6:
    risk_level = "Moderate"
else:
    risk_level = "High"
```

**Risk Level Formula:**
```
risk_level = {
    "Low" if risk_score < 0.30
    "Moderate" if 0.30 ≤ risk_score < 0.60
    "High" if risk_score ≥ 0.60
}
```

**Example:**
```
risk_score = 0.65

Since 0.65 ≥ 0.60:
  → risk_level = "High"
```

#### **Step 3: Confidence Calculation**
```python
confidence = max(probability)  # Maximum probability value
```

**Confidence Formula:**
```
confidence = max(prob_not_diabetic, prob_diabetic)

Example:
  probability = [0.35, 0.65]
  confidence = max(0.35, 0.65) = 0.65 (65%)
```

---

### **4. Complete Diabetes Calculation Example**

**Input Features:**
```
Pregnancies = 2
Glucose = 140 mg/dL
BloodPressure = 72 mmHg
SkinThickness = 35 mm
Insulin = 120 μU/mL
BMI = 33.6 kg/m²
DiabetesPedigreeFunction = 0.627
Age = 50 years
```

**Step-by-Step Calculation:**

1. **Feature Array:**
   ```
   X = [[2, 140, 72, 35, 120, 33.6, 0.627, 50]]
   Shape: (1, 8)
   ```

2. **Standardization:**
   ```
   Training statistics (example):
     Mean: [3.8, 120.0, 69.1, 20.5, 79.8, 32.0, 0.472, 33.2]
     Std:  [3.4, 32.0, 19.4, 16.0, 115.2, 7.9, 0.331, 11.8]
   
   Scaled Glucose:
     Z = (140 - 120.0) / 32.0 = 0.625
   
   Scaled BMI:
     Z = (33.6 - 32.0) / 7.9 = 0.203
   
   ... (calculated for all 8 features)
   ```

3. **Random Forest Prediction:**
   ```
   100 trees vote:
     Tree 1-35:  → 0 (not diabetic)
     Tree 36-100: → 1 (diabetic)
   
   Votes:
     votes_0 = 35
     votes_1 = 65
   ```

4. **Final Prediction:**
   ```
   prediction = 1 (diabetic)  # Majority vote
   ```

5. **Probability Calculation:**
   ```
   prob_not_diabetic = 35 / 100 = 0.35 (35%)
   prob_diabetic = 65 / 100 = 0.65 (65%)
   ```

6. **Risk Score:**
   ```
   risk_score = prob_diabetic = 0.65 (65%)
   ```

7. **Risk Level:**
   ```
   Since 0.65 ≥ 0.60:
     risk_level = "High"
   ```

8. **Confidence:**
   ```
   confidence = max(0.35, 0.65) = 0.65 (65%)
   ```

**Final Output:**
```json
{
  "prediction": "diabetic",
  "risk_score": 0.65,
  "risk_level": "High",
  "confidence": 0.65,
  "recommendation": "Please consult with a healthcare provider for proper screening and management.",
  "message": "The person is diabetic."
}
```

---

## 📐 **MATHEMATICAL FORMULAS SUMMARY**

### **Brain Tumor Prediction**

1. **Grayscale Conversion:**
   ```
   Gray = (R + G + B) / 3
   ```

2. **Normalization:**
   ```
   Normalized = Pixel_Value / 255.0
   ```

3. **Sigmoid Function:**
   ```
   σ(x) = 1 / (1 + e^(-x))
   ```

4. **Probability Calibration:**
   ```
   P_calibrated = min(max(P_raw, 0.01), 0.99)
   ```

5. **Complementary Probability:**
   ```
   P_no_tumor = 1 - P_tumor
   ```

6. **Confidence Level:**
   ```
   Level = {
     "high" if confidence ≥ 0.80
     "medium" if 0.70 ≤ confidence < 0.80
     "low" if confidence < 0.70
   }
   ```

### **Diabetes Prediction**

1. **Standardization (Z-Score):**
   ```
   Z = (X - μ) / σ
   ```

2. **Random Forest Voting:**
   ```
   Prediction = Majority(votes_1, votes_0)
   ```

3. **Probability:**
   ```
   P(diabetic) = votes_diabetic / n_trees
   ```

4. **Risk Level:**
   ```
   Level = {
     "Low" if risk < 0.30
     "Moderate" if 0.30 ≤ risk < 0.60
     "High" if risk ≥ 0.60
   }
   ```

5. **Confidence:**
   ```
   Confidence = max(P(diabetic), P(not_diabetic))
   ```

---

## 🔍 **KEY DIFFERENCES**

| Aspect | Brain Tumor | Diabetes |
|--------|-------------|----------|
| **Input** | Image (128×128×3) | 8 numeric features |
| **Preprocessing** | Grayscale, resize, normalize | Standardization (Z-score) |
| **Model** | MobileNetV2 (Deep Learning) | Random Forest (Ensemble) |
| **Output** | Sigmoid probability [0, 1] | Class probabilities [0, 1] |
| **Decision** | Threshold: 0.5 | Majority voting |
| **Calibration** | Clamp to [0.02, 0.98] | Direct probability |

---

## ✅ **VALIDATION FORMULAS**

### **Brain Tumor Validation:**
```
✓ 0.0 ≤ confidence ≤ 1.0
✓ prob_tumor + prob_no_tumor = 1.0
✓ label ∈ {"tumor", "no_tumor"}
✓ prob_tumor ≥ 0.02 and ≤ 0.98
```

### **Diabetes Validation:**
```
✓ 0.0 ≤ risk_score ≤ 1.0
✓ prob_diabetic + prob_not_diabetic = 1.0
✓ prediction ∈ {0, 1}
✓ confidence = max(probabilities)
```

---

*This document contains all mathematical formulas and calculations used in the prediction systems.*

