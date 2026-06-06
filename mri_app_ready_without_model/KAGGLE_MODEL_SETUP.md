# 🏆 Download Best Kaggle Brain Tumor Model

## Quick Setup

### Step 1: Install Kaggle API

```powershell
pip install kaggle
```

### Step 2: Set Up Kaggle Credentials

1. **Go to Kaggle:** https://www.kaggle.com/account
2. **Scroll to 'API' section**
3. **Click 'Create New API Token'**
4. **This downloads `kaggle.json`**
5. **Place it in:**
   - Windows: `C:\Users\YourUsername\.kaggle\kaggle.json`
   - Linux/Mac: `~/.kaggle/kaggle.json`

### Step 3: Download Best Model

```powershell
cd mri_app\backend
python download_kaggle_model.py
```

This will:
- ✅ Search for best brain tumor models on Kaggle
- ✅ Download the 99.4% accuracy model by Youssef Elebiary
- ✅ Save it as `brain_tumor_kaggle_best.keras`
- ✅ Backend will automatically use it!

---

## Best Models Available

### 1. Youssef Elebiary - 99.4% Accuracy ⭐ **RECOMMENDED**
- **Notebook:** https://www.kaggle.com/code/youssefelebiary/brain-tumor-mri-classification-99-4-accuracy
- **Accuracy:** 99.4%
- **Description:** High-accuracy CNN model for brain tumor classification

### 2. Sartaj Bhuvaji - CNN Classification
- **Notebook:** https://www.kaggle.com/code/sartajbhuvaji/brain-tumor-classification-using-cnn
- **Description:** CNN-based brain tumor classification

---

## Manual Download (If API doesn't work)

1. **Visit:** https://www.kaggle.com/code/youssefelebiary/brain-tumor-mri-classification-99-4-accuracy
2. **Click 'Output' tab**
3. **Download the model file** (.keras or .h5)
4. **Place in:** `my_project_folder/`
5. **Rename to:** `brain_tumor_kaggle_best.keras`

---

## After Download

The backend will automatically use the Kaggle model:

```powershell
python -m uvicorn app:app --reload --port 8000
```

You should see:
```
✅ Found KAGGLE BEST MODEL: brain_tumor_kaggle_best.keras (using this)
```

---

## Model Priority

The backend uses models in this order:
1. **PRIORITY 1:** `brain_tumor_kaggle_best.keras` ← **KAGGLE BEST MODEL**
2. **PRIORITY 2:** `brainTumor.keras` (old model)
3. **PRIORITY 3:** `brain_tumor_classifier.keras` (standard)
4. **PRIORITY 4:** Any other .keras file (fallback)

---

**✅ Ready to download!** Run `python download_kaggle_model.py` 🚀

