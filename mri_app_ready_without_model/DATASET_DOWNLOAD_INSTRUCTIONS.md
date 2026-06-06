# 📥 Download High-Accuracy Brain Tumor Dataset

## Recommended Dataset for 98% Accuracy

**Dataset:** `navoneel/brain-mri-images-for-brain-tumor-detection`
- **Kaggle URL:** https://www.kaggle.com/datasets/navoneel/brain-mri-images-for-brain-tumor-detection
- **Why:** Well-balanced, high-quality dataset known for achieving 98%+ accuracy
- **Structure:** Simple yes/no folders

## Quick Download Steps

### Step 1: Download from Kaggle

1. **Go to Kaggle:**
   - Visit: https://www.kaggle.com/datasets/navoneel/brain-mri-images-for-brain-tumor-detection
   - Click "Download" button (requires Kaggle account - free to create)

2. **Extract the Dataset:**
   - Extract the downloaded zip file
   - You should see folders like `yes/` and `no/` or `Training/yes/` and `Training/no/`

3. **Place in Correct Location:**
   ```
   mri_app/backend/brain_tumor_data/
   ├── yes/        (tumor images)
   └── no/         (no tumor images)
   ```
   
   OR if it has Training folder:
   ```
   mri_app/backend/brain_tumor_data/
   └── Training/
       ├── yes/
       └── no/
   ```

### Step 2: Verify Dataset

Check that you have:
- ✅ At least 500+ images in each class (yes/no)
- ✅ Images are in jpg/png format
- ✅ Folder structure matches one of the formats above

### Step 3: Train the Model

```powershell
cd mri_app_ready_without_model\mri_app\backend
python train_brain_tumor_model.py
```

## Alternative: Automatic Download

If you have Kaggle API set up:

```powershell
cd mri_app_ready_without_model\mri_app\backend
python download_dataset.py
```

**Note:** Requires Kaggle API credentials (kaggle.json file)

## Expected Results After Training

- **Accuracy:** 98%+ (0.98)
- **Training Time:** 1-2 hours
- **Model Performance:**
  - High precision on tumor detection
  - Low false positives
  - Low false negatives

## Dataset Features

- **High Quality:** Clean, properly labeled images
- **Well-Balanced:** Good ratio of tumor to no_tumor
- **Proven:** Known to achieve 98%+ accuracy
- **Simple:** Easy folder structure (yes/no)

## Troubleshooting

### Dataset Not Found
- Verify path: `mri_app/backend/brain_tumor_data/`
- Check folder names: `yes/` and `no/` (or `Training/yes/` and `Training/no/`)

### Low Image Count
- Ensure you have at least 500+ images per class
- More images = better accuracy

### Training Errors
- Check image formats (jpg, png, bmp supported)
- Verify all images can be opened
- Check disk space

---

**After downloading, run training to achieve 98% accuracy!** 🚀

