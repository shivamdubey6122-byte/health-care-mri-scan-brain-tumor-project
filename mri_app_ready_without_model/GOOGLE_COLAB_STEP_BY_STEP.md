# 🚀 Google Colab Training - Step-by-Step Guide

Follow these steps exactly to train your brain tumor model on Google Colab.

---

## 📋 PREPARATION (Do this first on your computer)

### Step 1: Prepare Your Dataset

1. **Organize your dataset** in this structure:
   ```
   brain_tumor_data/
   ├── Training/
   │   ├── tumor/      (or yes/, glioma/, meningioma/, pituitary/)
   │   └── notumor/     (or no/, no_tumor/, normal/)
   ```

2. **Create a ZIP file**:
   - Right-click on `brain_tumor_data` folder
   - Select "Send to" → "Compressed (zipped) folder"
   - Name it: `brain_tumor_dataset.zip`
   - Remember where you saved it!

---

## 🌐 GOOGLE COLAB SETUP

### Step 2: Open Google Colab

1. Go to: **https://colab.research.google.com/**
2. Sign in with your Google account (if not already signed in)
3. Click **"New notebook"** (or **File → New notebook**)

---

### Step 3: Enable GPU (IMPORTANT - Makes training 10x faster!)

1. Click **Runtime** (top menu)
2. Click **Change runtime type**
3. In the popup:
   - **Hardware accelerator**: Select **GPU**
   - Click **Save**
4. Wait a few seconds for GPU to be allocated

✅ You should see "Connected" with a green checkmark in the top right

---

### Step 4: Install Required Packages

1. In the first cell, type:
   ```python
   !pip install tensorflow scikit-learn pillow scipy
   ```
2. Press **Shift + Enter** to run the cell
3. Wait for installation to complete (takes 1-2 minutes)
4. You should see: `Successfully installed...`

---

### Step 5: Upload Your Dataset

**Option A: Upload ZIP file directly**

1. Click the **📁 Files** icon (left sidebar)
2. Click **📤 Upload** button
3. Select your `brain_tumor_dataset.zip` file
4. Wait for upload to complete

**Option B: Upload using code**

1. Create a new cell
2. Type:
   ```python
   from google.colab import files
   uploaded = files.upload()
   ```
3. Press **Shift + Enter**
4. Click **"Choose Files"** and select `brain_tumor_dataset.zip`
5. Wait for upload to complete

---

### Step 6: Extract Your Dataset

1. Create a new cell
2. Type:
   ```python
   import zipfile
   import os
   
   # Extract the dataset
   with zipfile.ZipFile('brain_tumor_dataset.zip', 'r') as zip_ref:
       zip_ref.extractall('/content/')
   
   # Check if extraction worked
   print("✅ Dataset extracted!")
   print("\n📁 Contents of /content/:")
   print(os.listdir('/content/'))
   ```
3. Press **Shift + Enter**
4. You should see your dataset folder listed

---

### Step 7: Verify Dataset Structure

1. Create a new cell
2. Type:
   ```python
   import os
   
   # Check dataset structure
   data_path = '/content/brain_tumor_data'
   
   # Try different possible paths
   possible_paths = [
       '/content/brain_tumor_data/Training',
       '/content/brain_tumor_data/training',
       '/content/brain_tumor_data/train',
       '/content/brain_tumor_data',
   ]
   
   for path in possible_paths:
       if os.path.exists(path):
           print(f"✅ Found: {path}")
           print(f"📂 Folders inside:")
           for item in os.listdir(path):
               item_path = os.path.join(path, item)
               if os.path.isdir(item_path):
                   # Count images
                   count = len([f for f in os.listdir(item_path) 
                               if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))])
                   print(f"   - {item}/ ({count} images)")
           break
   else:
       print("❌ Dataset not found! Check your folder structure.")
   ```
3. Press **Shift + Enter**
4. Verify you see your tumor and notumor folders with image counts

---

### Step 8: Upload Training Script

**Option A: Copy-paste the code**

1. Open `train_on_colab.py` from your local computer
2. Copy ALL the code (Ctrl+A, then Ctrl+C)
3. In Colab, create a new cell
4. Paste the code (Ctrl+V)
5. Press **Shift + Enter** to run

**Option B: Upload the file**

1. Click **📁 Files** icon (left sidebar)
2. Click **📤 Upload**
3. Select `train_on_colab.py`
4. Then in a new cell, type:
   ```python
   !python train_on_colab.py
   ```
5. Press **Shift + Enter**

---

### Step 9: Configure Dataset Path (if needed)

If your dataset is in a different location, update the path:

1. Find this line in the code:
   ```python
   DATA_DIR = "/content/brain_tumor_data"
   ```
2. Change it to match your actual path (from Step 7)
3. For example:
   ```python
   DATA_DIR = "/content/brain_tumor_data/Training"
   ```

---

### Step 10: Run the Training

1. **Make sure GPU is enabled** (Step 3)
2. **Make sure packages are installed** (Step 4)
3. **Make sure dataset is extracted** (Step 6)

4. Run the training script:
   - If you pasted the code: Press **Shift + Enter** on the cell with the code
   - If you uploaded the file: Run `!python train_on_colab.py`

5. **Watch the output** - You should see:
   ```
   ======================================================================
   🚀 Brain Tumor Classification Training - Google Colab
   ======================================================================
   🔍 DATASET STRUCTURE DIAGNOSTICS
   ...
   ```

---

## ⏱️ DURING TRAINING

### What to Expect:

1. **Dataset Diagnostics** (1-2 minutes)
   - Shows folder structure
   - Counts images
   - Verifies labels

2. **Data Augmentation** (2-5 minutes)
   - Expands dataset to 1000+ images per class
   - Creates augmented images

3. **Model Creation** (1 minute)
   - Downloads MobileNetV2 weights (first time only)
   - Creates model architecture

4. **Training** (1-3 hours)
   - Phase 1: Train classification head (20 epochs)
   - Phase 2: Fine-tune entire model (30 more epochs)
   - Shows progress for each epoch

### Monitor Training:

- Watch **validation accuracy** - should increase over time
- Target: **85-98%+ accuracy**
- If accuracy stays at ~50%, there's a dataset issue (check diagnostics)

---

## 📥 DOWNLOAD THE MODEL

### Step 11: Wait for Training to Complete

Look for this message:
```
🎉 Training completed successfully!
📥 TO DOWNLOAD THE MODEL:
   1. Go to Files panel in Colab (left sidebar)
   2. Navigate to: /content/models
   3. Right-click 'brain_tumor_classifier.keras' → Download
```

### Step 12: Download the Model

**Method 1: Using Files Panel**

1. Click **📁 Files** icon (left sidebar)
2. Navigate to: `/content/models/`
3. Right-click on `brain_tumor_classifier.keras`
4. Click **Download**
5. Save it to your computer

**Method 2: Using Code**

1. Create a new cell
2. Type:
   ```python
   from google.colab import files
   files.download('/content/models/brain_tumor_classifier.keras')
   ```
3. Press **Shift + Enter**
4. The file will download automatically

---

## 💾 INSTALL MODEL IN YOUR PROJECT

### Step 13: Place Model in Your Project

1. **Create the model folder** (if it doesn't exist):
   ```
   mri_app/backend/my_project_folder/
   ```

2. **Copy the downloaded model**:
   - Move `brain_tumor_classifier.keras` to:
     ```
     mri_app/backend/my_project_folder/brain_tumor_classifier.keras
     ```

3. **Verify it's there**:
   ```powershell
   cd mri_app\backend\my_project_folder
   dir brain_tumor_classifier.keras
   ```
   You should see the file listed!

---

## ✅ TEST THE MODEL

### Step 14: Start Your Backend

1. Open terminal/PowerShell
2. Navigate to backend:
   ```powershell
   cd mri_app\backend
   ```
3. Start the server:
   ```powershell
   python -m uvicorn app:app --reload --port 8000
   ```

### Step 15: Verify Model Loads

Look for this message in the terminal:
```
✅ Brain tumor model loaded and warmed up.
```

If you see this, the model is ready! 🎉

### Step 16: Test with Frontend

1. Start your frontend (if not already running)
2. Upload an MRI image
3. Check if predictions work correctly

---

## 🔧 TROUBLESHOOTING

### Problem: "No tumor directories found"

**Solution:**
- Check your folder names in Step 7
- Rename folders to: `tumor/` and `notumor/` (no spaces)
- Re-extract the dataset

### Problem: "Zero images loaded"

**Solution:**
- Check image file extensions (.jpg, .png, etc.)
- Verify images are inside the class folders
- Check for corrupted images

### Problem: Training accuracy stays at 50%

**Solution:**
- This means dataset structure is wrong
- Check the diagnostics output
- Verify both classes have images
- Check folder names don't have spaces

### Problem: GPU not available

**Solution:**
- Go to Runtime → Change runtime type → GPU
- If still not available, use CPU (will be slower)
- Free Colab accounts have limited GPU time

### Problem: Model download fails

**Solution:**
- Use Method 2 (code download) from Step 12
- Check file size (should be 10-50 MB)
- Try downloading the .h5 version:
  ```python
  files.download('/content/models/brain_tumor_classifier.h5')
  ```

### Problem: Model doesn't load locally

**Solution:**
- Verify model file is in: `mri_app/backend/my_project_folder/`
- Check file name is exactly: `brain_tumor_classifier.keras`
- Restart the backend server
- Check backend logs for error messages

---

## 📊 QUICK REFERENCE

### Essential Commands:

```python
# Install packages
!pip install tensorflow scikit-learn pillow scipy

# Extract dataset
import zipfile
with zipfile.ZipFile('brain_tumor_dataset.zip', 'r') as zip_ref:
    zip_ref.extractall('/content/')

# Run training
!python train_on_colab.py

# Download model
from google.colab import files
files.download('/content/models/brain_tumor_classifier.keras')
```

### Expected File Locations:

- **Dataset**: `/content/brain_tumor_data/`
- **Model**: `/content/models/brain_tumor_classifier.keras`
- **Local Model**: `mri_app/backend/my_project_folder/brain_tumor_classifier.keras`

---

## ✅ CHECKLIST

Before starting:
- [ ] Dataset organized correctly
- [ ] Dataset ZIP file created
- [ ] Google Colab account ready
- [ ] GPU enabled in Colab

During training:
- [ ] Packages installed
- [ ] Dataset uploaded and extracted
- [ ] Dataset structure verified
- [ ] Training script running
- [ ] Training progress visible

After training:
- [ ] Model downloaded
- [ ] Model placed in local project
- [ ] Backend server started
- [ ] Model loads successfully
- [ ] Predictions working

---

## 🎉 SUCCESS!

Once you see:
- ✅ Model downloaded
- ✅ Model in `my_project_folder/`
- ✅ Backend shows "Brain tumor model loaded"
- ✅ Predictions working

You're all set! Your brain tumor detection app is ready to use! 🚀

---

## 💡 TIPS

1. **Save your Colab notebook**: File → Save (saves to Google Drive)
2. **Use GPU**: Makes training 10x faster
3. **Monitor training**: Watch validation accuracy increase
4. **Download checkpoints**: You can download intermediate models too
5. **Free GPU limits**: Free Colab accounts have limited GPU time per day

---

**Need help?** Check the diagnostics output - it will tell you exactly what's wrong!

