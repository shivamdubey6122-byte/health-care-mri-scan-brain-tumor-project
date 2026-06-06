# 🔄 Using Old Dataset (yes/no folders)

## ✅ Current Setup

Your old dataset structure:
```
brain_tumor_data/
├── yes/     (155 images - tumor)
└── no/      (98 images - no_tumor)
```

This is the **old dataset** that was kept on hold. It's simpler and known to work!

---

## 🚀 Steps to Train with Old Dataset

### Step 1: Verify Dataset
The training script will automatically detect and use the `yes/` and `no/` folders.

### Step 2: Train the Model
```powershell
cd mri_app\backend
python train_brain_tumor_model.py
```

**What will happen:**
1. ✅ Script detects `yes/` and `no/` folders
2. ✅ Loads images from both folders
3. ✅ Augments to 1000+ images per class (automatically)
4. ✅ Trains using MobileNetV2 transfer learning
5. ✅ Saves model as `brain_tumor_classifier.keras`

### Step 3: Rename Model (Optional)
After training, rename to match your preferred name:
```powershell
cd my_project_folder
Rename-Item brain_tumor_classifier.keras brainTumor.keras
```

### Step 4: Start Backend
```powershell
python -m uvicorn app:app --reload --port 8000
```

### Step 5: Test with Frontend
- Upload MRI images
- Should show correct predictions (tumor/no_tumor)

---

## 📊 Dataset Info

**Current Dataset:**
- `yes/` folder: 155 tumor images
- `no/` folder: 98 no_tumor images
- **Total: 253 images**

**After Augmentation:**
- Will be expanded to 1000+ images per class
- Total: 2000+ images for training

---

## ✅ What's Configured

1. ✅ Training script prioritizes `yes/` and `no/` folders
2. ✅ Backend uses `brainTumor.keras` model
3. ✅ Preprocessing matches training exactly
4. ✅ Frontend ready to display results

---

## 🎯 Expected Results

After training:
- Model saved to `my_project_folder/`
- Backend automatically loads it
- Frontend shows correct predictions
- Accuracy should be 85-98%+

---

**Ready to train!** Just run: `python train_brain_tumor_model.py`

