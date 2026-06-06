# 🔄 Re-Download Kaggle Model

## ✅ Easiest Method: Use the Script

Just run this command:

```powershell
cd mri_app\backend
python download_kaggle_model_simple.py
```

This script will:
- ✅ Check if Kaggle CLI is installed
- ✅ Download the model automatically
- ✅ Rename it to `brain_tumor_kaggle_best.keras`
- ✅ Place it in `my_project_folder/`

---

## 📋 Method 2: Manual CLI Command

If you prefer to do it manually:

```powershell
cd mri_app\backend
kaggle kernels output youssefelebiary/brain-tumor-mri-classification-99-4-accuracy -p my_project_folder
```

Then rename the downloaded file to `brain_tumor_kaggle_best.keras` if needed.

---

## ⚠️ Before Downloading

### 1. Check Kaggle Credentials

Your credentials are already set up at:
- `C:\Users\shiva\.kaggle\kaggle.json`

If you need to verify:
```powershell
python setup_kaggle_credentials.py
```

### 2. Install Kaggle CLI (if not installed)

```powershell
pip install kaggle
```

---

## 🔍 After Download

1. **Check the file exists:**
   ```powershell
   dir my_project_folder\brain_tumor_kaggle_best.keras
   ```

2. **Verify it's not corrupted:**
   ```powershell
   python test_model_loading.py
   ```

3. **Restart backend:**
   ```powershell
   python -m uvicorn app:app --reload --port 8000
   ```

   You should see:
   ```
   ✅ Found KAGGLE BEST MODEL: brain_tumor_kaggle_best.keras (using this)
   ```

---

## 🎯 Quick Steps Summary

1. **Run the script:**
   ```powershell
   cd mri_app\backend
   python download_kaggle_model_simple.py
   ```

2. **Restart backend** (if running)

3. **Done!** The backend will automatically use the new Kaggle model.

---

**That's it!** The script handles everything automatically. 🚀

