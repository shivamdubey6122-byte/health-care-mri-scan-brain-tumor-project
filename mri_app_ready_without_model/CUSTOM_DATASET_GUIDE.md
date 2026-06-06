# 📁 Training with a Custom Dataset

## Quick Setup

### Step 1: Prepare Your Dataset

Your dataset should have one of these structures:

**Option A: Simple yes/no folders (Recommended)**
```
your_dataset/
├── yes/        (tumor images)
└── no/         (no tumor images)
```

**Option B: Training/Testing folders**
```
your_dataset/
├── Training/
│   ├── tumor/      (or glioma, meningioma, pituitary)
│   └── notumor/    (or no_tumor, normal)
└── Testing/
```

**Option C: Direct class folders**
```
your_dataset/
├── tumor/
└── notumor/
```

---

## Step 2: Update Training Script

Open `train_brain_tumor_model.py` and find this section (around line 25):

```python
# ============================================
# CUSTOM DATASET PATH - Change this to use a different dataset!
# ============================================
# Option 1: Use default dataset (brain_tumor_data folder)
DATA_DIR = os.path.join(BASE_DIR, "brain_tumor_data")

# Option 2: Use a custom dataset path (uncomment and set your path)
# DATA_DIR = r"C:\path\to\your\custom\dataset"
```

**Change it to your dataset path:**

```python
# Use your custom dataset
DATA_DIR = r"C:\Users\shiva\Downloads\my_custom_dataset"
```

Or if your dataset is in the project folder:

```python
DATA_DIR = os.path.join(BASE_DIR, "my_custom_dataset")
```

---

## Step 3: Run Training

```powershell
cd mri_app\backend
python train_brain_tumor_model.py
```

---

## Supported Image Formats

- `.jpg` / `.jpeg`
- `.png`
- `.bmp`
- `.tiff`

---

## Dataset Requirements

✅ **Minimum:**
- At least 50 images per class (tumor and no_tumor)
- More is better! Aim for 500+ per class

✅ **Recommended:**
- 1000+ images per class
- Balanced classes (similar number of tumor and no_tumor images)
- High-quality, properly labeled images

---

## Example: Using a Different Dataset

### Example 1: Dataset in Downloads folder
```python
DATA_DIR = r"C:\Users\shiva\Downloads\brain_tumor_dataset"
```

### Example 2: Dataset in project folder
```python
DATA_DIR = os.path.join(BASE_DIR, "new_dataset")
```

### Example 3: Dataset on another drive
```python
DATA_DIR = r"D:\Datasets\brain_tumor_mri"
```

---

## What Happens During Training

1. ✅ Script detects your dataset automatically
2. ✅ Loads images from tumor and no_tumor folders
3. ✅ Augments to 1000+ images per class (if needed)
4. ✅ Trains with MobileNetV2 transfer learning
5. ✅ Saves model to `my_project_folder/brain_tumor_classifier.keras`

---

## Troubleshooting

**Error: "Could not find training data"**
- Check that `DATA_DIR` path is correct
- Verify your dataset has `yes/` and `no/` folders OR `Training/` folder
- Make sure the path uses forward slashes or raw string (r"...")

**Error: "No tumor class found"**
- Check folder names match: `tumor`, `yes`, `glioma`, `meningioma`, `pituitary`
- Check no_tumor names: `notumor`, `no_tumor`, `no`, `normal`

**Low accuracy**
- Ensure you have enough images (500+ per class recommended)
- Check that images are properly labeled
- Verify dataset is balanced (similar number of tumor/no_tumor)

---

## Quick Test

After training, test your model:

```powershell
# Start backend
python -m uvicorn app:app --reload --port 8000

# In another terminal, test prediction
python test_prediction.py
```

---

**That's it!** Just change `DATA_DIR` in the training script and run it. 🚀

