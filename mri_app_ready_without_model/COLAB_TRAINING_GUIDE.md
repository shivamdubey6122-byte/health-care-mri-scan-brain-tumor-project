# 🚀 Google Colab Training Guide

This guide will help you train the brain tumor model on Google Colab and download it back to your local machine.

## 📋 Step-by-Step Instructions

### Step 1: Prepare Your Dataset

1. **Organize your dataset** with this structure:
   ```
   brain_tumor_data/
   ├── Training/          (or training/, train/, or directly in brain_tumor_data/)
   │   ├── tumor/         (or yes/, glioma/, meningioma/, pituitary/)
   │   └── notumor/       (or no/, no_tumor/, normal/)
   └── Testing/           (optional)
   ```

2. **Create a ZIP file** of your dataset:
   - Compress the `brain_tumor_data` folder (or your dataset folder)
   - Name it: `brain_tumor_dataset.zip`

### Step 2: Upload to Google Colab

1. **Open Google Colab**: https://colab.research.google.com/

2. **Create a new notebook** or open an existing one

3. **Upload the training script**:
   - Option A: Upload `train_on_colab.py` file
   - Option B: Copy-paste the code into Colab cells

4. **Upload your dataset**:
   ```python
   # Run this in a Colab cell to upload your dataset
   from google.colab import files
   uploaded = files.upload()  # Select your brain_tumor_dataset.zip
   ```

5. **Extract the dataset**:
   ```python
   # Run this in a Colab cell
   import zipfile
   import os
   
   # Extract the zip file
   with zipfile.ZipFile('brain_tumor_dataset.zip', 'r') as zip_ref:
       zip_ref.extractall('/content/')
   
   # Check if extraction worked
   print("Dataset extracted!")
   print(os.listdir('/content/'))
   ```

### Step 3: Configure Paths (if needed)

If your dataset structure is different, update the `DATA_DIR` variable in the script:

```python
DATA_DIR = "/content/brain_tumor_data"  # Change this to match your structure
```

### Step 4: Install Required Packages

Run this in a Colab cell:

```python
!pip install tensorflow scikit-learn pillow scipy
```

### Step 5: Run the Training Script

**Option A: Run as Python script**
```python
# Upload the train_on_colab.py file first, then run:
!python train_on_colab.py
```

**Option B: Run cell by cell**
- Copy the code from `train_on_colab.py`
- Paste into Colab cells
- Run each cell sequentially

### Step 6: Monitor Training

The script will show:
- ✅ Dataset structure diagnostics
- ✅ Label verification
- ✅ Training progress
- ✅ Validation accuracy
- ✅ Final model metrics

### Step 7: Download the Trained Model

1. **Wait for training to complete** (may take 1-3 hours depending on dataset size)

2. **Download the model**:
   - Go to **Files** panel (left sidebar in Colab)
   - Navigate to `/content/models/`
   - Right-click `brain_tumor_classifier.keras`
   - Click **Download**

3. **Alternative download method**:
   ```python
   # Run this in a Colab cell after training
   from google.colab import files
   files.download('/content/models/brain_tumor_classifier.keras')
   ```

### Step 8: Place Model in Your Local Project

1. **Create the model directory** (if it doesn't exist):
   ```
   mri_app/backend/my_project_folder/
   ```

2. **Copy the downloaded model**:
   - Move `brain_tumor_classifier.keras` to:
     ```
     mri_app/backend/my_project_folder/brain_tumor_classifier.keras
     ```

3. **Verify the model is in place**:
   ```powershell
   cd mri_app\backend\my_project_folder
   dir brain_tumor_classifier.keras
   ```

### Step 9: Test the Model Locally

1. **Start your backend server**:
   ```powershell
   cd mri_app\backend
   python -m uvicorn app:app --reload --port 8000
   ```

2. **Check if model loads**:
   - Look for: `✅ Brain tumor model loaded and warmed up.`
   - If you see this, the model is ready!

3. **Test with the frontend**:
   - Upload an MRI image
   - Check if predictions work correctly

## 🔍 Troubleshooting

### Problem: "No tumor directories found"

**Solution:**
- Check your folder names match expected patterns
- Rename folders to: `tumor/` and `notumor/` (no spaces)
- Verify dataset path is correct

### Problem: "Zero images loaded"

**Solution:**
- Check image file extensions (.jpg, .png, etc.)
- Verify images are inside the class folders
- Check for corrupted images

### Problem: "Only 1 class found"

**Solution:**
- Ensure you have BOTH `tumor/` and `notumor/` folders
- Check folder names don't have spaces
- Verify images are loading from both folders

### Problem: Model download fails

**Solution:**
- Use the alternative download method (code snippet above)
- Check file size (should be ~10-50 MB)
- Try downloading the .h5 version instead

### Problem: Model doesn't load locally

**Solution:**
- Verify model file is in: `mri_app/backend/my_project_folder/`
- Check file name is exactly: `brain_tumor_classifier.keras`
- Restart the backend server after placing the model

## 📊 Expected Results

After successful training, you should see:

- **Validation Accuracy**: 85-98%+
- **Model File Size**: 10-50 MB
- **Training Time**: 1-3 hours (depending on dataset size)
- **Final Model**: `brain_tumor_classifier.keras`

## 💡 Tips

1. **Use GPU in Colab**: 
   - Runtime → Change runtime type → GPU
   - This speeds up training significantly

2. **Monitor Training**:
   - Watch validation accuracy
   - Stop early if accuracy plateaus

3. **Save Checkpoints**:
   - The script automatically saves the best model
   - You can download intermediate checkpoints too

4. **Dataset Size**:
   - Minimum: 100+ images per class
   - Recommended: 500+ images per class
   - The script will augment to 1000+ per class automatically

## ✅ Quick Checklist

- [ ] Dataset organized correctly
- [ ] Dataset uploaded to Colab
- [ ] Dataset extracted
- [ ] Required packages installed
- [ ] Training script running
- [ ] Model training completed
- [ ] Model downloaded
- [ ] Model placed in local project
- [ ] Backend server started
- [ ] Model loads successfully
- [ ] Predictions working

## 🎉 Success!

Once the model is in place and the backend loads it, you're ready to use the brain tumor detection app!

