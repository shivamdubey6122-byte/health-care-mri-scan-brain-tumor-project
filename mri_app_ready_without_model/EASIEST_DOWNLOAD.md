# 🚀 Easiest Way to Download Kaggle Model

## ✅ Use This Command Directly

```powershell
cd mri_app\backend
kaggle kernels output youssefelebiary/brain-tumor-mri-classification-99-4-accuracy -p my_project_folder
```

---

## 📋 Prerequisites

### 1. Install Kaggle CLI
```powershell
pip install kaggle
```

### 2. Set Up Credentials
1. Go to: https://www.kaggle.com/account
2. Click **"Create New API Token"**
3. This downloads `kaggle.json`
4. Place it in: `C:\Users\shiva\.kaggle\kaggle.json`
   - Create `.kaggle` folder if it doesn't exist

---

## 🎯 Run the Command

```powershell
kaggle kernels output youssefelebiary/brain-tumor-mri-classification-99-4-accuracy -p my_project_folder
```

This will:
- ✅ Download all output files from the notebook
- ✅ Save them to `my_project_folder/`
- ✅ Include the model file

---

## 📦 After Download

1. **Find the model file** in `my_project_folder/`
   - Look for `.keras`, `.h5`, or `.pb` files
   - Usually the largest file (> 10MB)

2. **Rename to target name** (if needed):
   ```powershell
   cd my_project_folder
   Rename-Item <downloaded_file> brain_tumor_kaggle_best.keras
   ```

3. **Or use the helper script:**
   ```powershell
   python download_kaggle_model_simple.py
   ```
   (This does everything automatically!)

---

## ✅ Verify

Check the file exists:
```powershell
dir my_project_folder\brain_tumor_kaggle_best.keras
```

---

## 🚀 Start Backend

```powershell
python -m uvicorn app:app --reload --port 8000
```

You should see:
```
✅ Found KAGGLE BEST MODEL: brain_tumor_kaggle_best.keras (using this)
```

---

**That's it!** The CLI command is the simplest way. 🎉

