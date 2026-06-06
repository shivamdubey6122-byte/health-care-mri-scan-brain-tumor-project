# ⚡ Google Colab Quick Start (5 Minutes Setup)

## 🎯 Fast Setup Guide

### 1️⃣ Open Colab & Enable GPU
```
1. Go to: https://colab.research.google.com/
2. Click: Runtime → Change runtime type → GPU → Save
```

### 2️⃣ Install Packages
```python
!pip install tensorflow scikit-learn pillow scipy
```
Press **Shift + Enter**

### 3️⃣ Upload Dataset
- Click **📁 Files** (left sidebar) → **📤 Upload**
- Select `brain_tumor_dataset.zip`
- Wait for upload

### 4️⃣ Extract Dataset
```python
import zipfile
with zipfile.ZipFile('brain_tumor_dataset.zip', 'r') as zip_ref:
    zip_ref.extractall('/content/')
print("✅ Extracted!")
```
Press **Shift + Enter**

### 5️⃣ Upload Training Script
- Click **📁 Files** → **📤 Upload**
- Select `train_on_colab.py`

### 6️⃣ Run Training
```python
!python train_on_colab.py
```
Press **Shift + Enter**

⏱️ **Wait 1-3 hours for training**

### 7️⃣ Download Model
```python
from google.colab import files
files.download('/content/models/brain_tumor_classifier.keras')
```
Press **Shift + Enter**

### 8️⃣ Place in Project
```
Move downloaded file to:
mri_app/backend/my_project_folder/brain_tumor_classifier.keras
```

---

## ✅ Done!

Start your backend and test! 🚀

**Full guide**: See `GOOGLE_COLAB_STEP_BY_STEP.md` for detailed instructions.
