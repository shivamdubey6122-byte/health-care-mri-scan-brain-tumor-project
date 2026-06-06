# 🔄 Re-Download Kaggle Model - Step by Step

## ✅ Step 1: Delete Corrupted File (Already Done!)

The corrupted `brain_tumor_kaggle_best.keras` has been deleted.

---

## 📥 Step 2: Re-Download

Run this command to force download:

```powershell
cd mri_app\backend
kaggle kernels output youssefelebiary/brain-tumor-mri-classification-99-4-accuracy -p my_project_folder --force
```

**Note:** The `--force` flag will re-download even if files exist.

---

## 🔍 Step 3: Find and Rename the Model

After download, look for model files in `my_project_folder/`:
- Look for `.keras`, `.h5`, or `.pb` files
- Usually the largest file (> 10MB)

Rename it to `brain_tumor_kaggle_best.keras`:
```powershell
cd my_project_folder
# Find the downloaded model file, then:
Rename-Item <downloaded_model_file> brain_tumor_kaggle_best.keras
```

---

## ✅ Step 4: Verify It's Not Corrupted

Test if the model loads:
```powershell
python test_model_loading.py
```

You should see:
```
✅ Model loaded successfully!
```

---

## 🚀 Step 5: Restart Backend

```powershell
python -m uvicorn app:app --reload --port 8000
```

You should see:
```
✅ Found KAGGLE BEST MODEL: brain_tumor_kaggle_best.keras (using this)
```

---

## ⚠️ Alternative: Use the Script

Or use the automatic script (but delete the corrupted file first):
```powershell
python download_kaggle_model_simple.py
```

---

**The corrupted file is deleted. Run the download command when ready!** 🚀

