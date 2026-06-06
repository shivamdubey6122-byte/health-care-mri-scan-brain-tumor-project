# 🚀 Quick Start - Using Old Dataset

## ✅ What's Ready

- ✅ Training script updated to use `yes/` and `no/` folders
- ✅ Backend configured to use `brainTumor.keras` model
- ✅ Preprocessing fixed to match training
- ✅ Frontend ready to display results

---

## 🎯 3 Simple Steps

### Step 1: Train the Model
```powershell
cd mri_app\backend
python train_brain_tumor_model.py
```

**What happens:**
- Uses `yes/` folder (155 images) → tumor class
- Uses `no/` folder (98 images) → no_tumor class
- Augments to 1000+ images per class automatically
- Trains with MobileNetV2
- Saves model to `my_project_folder/brain_tumor_classifier.keras`

**Time:** 1-3 hours (depending on your computer)

---

### Step 2: Rename Model (Optional)
```powershell
cd my_project_folder
Rename-Item brain_tumor_classifier.keras brainTumor.keras
```

(Backend will find it either way, but `brainTumor.keras` is preferred)

---

### Step 3: Start Backend & Frontend

**Backend:**
```powershell
cd mri_app\backend
python -m uvicorn app:app --reload --port 8000
```

**Frontend:**
```powershell
cd mri_app\frontend
npm run dev
```

---

## ✅ Test It

1. Open frontend in browser
2. Upload a brain tumor MRI → Should show "🔴 TUMOR DETECTED"
3. Upload a no tumor MRI → Should show "🟢 NO TUMOR DETECTED"

---

## 📊 Your Dataset

**Old Dataset (yes/no):**
- `yes/` folder: 155 images (tumor)
- `no/` folder: 98 images (no_tumor)
- **Total: 253 images**

**After augmentation:**
- Will expand to 1000+ per class
- Total: 2000+ images for training

---

## 🎉 That's It!

Everything is configured. Just run the training script and you're good to go!

**Command:**
```powershell
python train_brain_tumor_model.py
```

