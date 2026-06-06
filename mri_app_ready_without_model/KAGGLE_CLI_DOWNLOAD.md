# 📥 Download Kaggle Model Using CLI Command

## ✅ Correct Command Format

You can download the model directly using the Kaggle CLI:

```powershell
kaggle kernels output youssefelebiary/brain-tumor-mri-classification-99-4-accuracy -p my_project_folder
```

---

## 🚀 Quick Steps

### Step 1: Install Kaggle CLI
```powershell
pip install kaggle
```

### Step 2: Set Up Credentials
1. Go to: https://www.kaggle.com/account
2. Click "Create New API Token"
3. Place `kaggle.json` in: `C:\Users\shiva\.kaggle\`

### Step 3: Download Model
```powershell
cd mri_app\backend
kaggle kernels output youssefelebiary/brain-tumor-mri-classification-99-4-accuracy -p my_project_folder
```

### Step 4: Rename Model (if needed)
```powershell
cd my_project_folder
# Find the downloaded model file and rename it
Rename-Item <downloaded_file_name> brain_tumor_kaggle_best.keras
```

---

## 🔍 What Files Will Be Downloaded?

The command downloads all output files from the notebook. Look for:
- `.keras` files
- `.h5` files
- `.pb` files
- Usually the largest file is the model

---

## ✅ After Download

The backend will automatically use the model if it's named `brain_tumor_kaggle_best.keras` or if it's the only model file in the folder.

Start backend:
```powershell
python -m uvicorn app:app --reload --port 8000
```

---

**That's it!** The CLI command is the easiest way to download. 🎉

