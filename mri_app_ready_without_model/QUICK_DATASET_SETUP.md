# 🚀 Quick Dataset Setup Guide

## Method 1: Use Helper Script (Easiest)

```powershell
cd mri_app\backend
python set_custom_dataset.py
```

Enter your dataset path when prompted. The script will automatically update the training script.

---

## Method 2: Manual Setup

### Step 1: Open Training Script
Open `train_brain_tumor_model.py` in a text editor.

### Step 2: Find DATA_DIR (around line 25-30)

Look for this section:
```python
# ============================================
# CUSTOM DATASET PATH - Change this to use a different dataset!
# ============================================
DATA_DIR = os.path.join(BASE_DIR, "brain_tumor_data")
```

### Step 3: Change to Your Dataset Path

**Example 1: Dataset in Downloads**
```python
DATA_DIR = r"C:\Users\shiva\Downloads\my_brain_tumor_dataset"
```

**Example 2: Dataset in Project Folder**
```python
DATA_DIR = os.path.join(BASE_DIR, "my_custom_dataset")
```

**Example 3: Dataset on Another Drive**
```python
DATA_DIR = r"D:\Datasets\brain_tumor_mri"
```

### Step 4: Save and Run Training
```powershell
python train_brain_tumor_model.py
```

---

## Dataset Structure

Your dataset should have one of these structures:

### ✅ Structure 1: Simple (Recommended)
```
your_dataset/
├── yes/        (tumor images)
└── no/         (no tumor images)
```

### ✅ Structure 2: Training/Testing
```
your_dataset/
├── Training/
│   ├── tumor/
│   └── notumor/
└── Testing/
```

### ✅ Structure 3: Direct Folders
```
your_dataset/
├── tumor/
└── notumor/
```

---

## Supported Formats

- `.jpg` / `.jpeg`
- `.png`
- `.bmp`
- `.tiff`

---

## Requirements

- ✅ At least 50 images per class (more is better!)
- ✅ Balanced classes (similar number of tumor/no_tumor)
- ✅ Properly labeled images

---

## Quick Test

After training, test your model:

```powershell
# Start backend
python -m uvicorn app:app --reload --port 8000
```

Then upload an image through the frontend to test!

---

**That's it!** Just change `DATA_DIR` and run training. 🎉

