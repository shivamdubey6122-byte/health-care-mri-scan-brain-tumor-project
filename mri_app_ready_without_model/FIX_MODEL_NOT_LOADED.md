# 🔧 Fix: "Model not loaded" Error

## Error Message
```
Prediction failed: Model not loaded. Check server logs.
```

## Quick Fix Steps

### Step 1: Check if Model File Exists

```powershell
# Navigate to backend directory
cd mri_app_ready_without_model\mri_app\backend

# Check if model file exists
dir my_project_folder\*.keras
dir my_project_folder\*.h5
```

**If no model files found:**
→ You need to train the model first!

### Step 2: Train the Model

```powershell
# Make sure you have the dataset
# Download from: https://www.kaggle.com/datasets/navoneel/brain-mri-images-for-brain-tumor-detection
# Extract to: brain_tumor_data/

# Train the model
python train_brain_tumor_model.py
```

**Expected output:**
- Model will be saved to `my_project_folder/brain_tumor_classifier_best_accuracy.keras`
- Training takes 30-60 minutes

### Step 3: Check Backend Logs

When you start the backend, you should see:

**✅ Good (Model Loaded):**
```
🔍 Searching brain tumor model in: ...
📦 Found brain tumor model: ...\brain_tumor_classifier.keras
🧩 Model input_shape: (None, 128, 128, 1)
📐 Using IMG_SIZE = [128, 128], CHANNELS = 1
✅ Brain tumor model loaded and warmed up.
```

**❌ Bad (Model Not Found):**
```
🔍 Searching brain tumor model in: ...
⚠️  No brain_tumor_classifier.keras/.h5 found - brain tumor prediction will be unavailable
```

### Step 4: Restart Backend

After training the model:

```powershell
# Stop backend (Ctrl+C if running)
# Then restart:
python -m uvicorn app:app --reload --port 8000
```

## Common Issues & Solutions

### Issue 1: Model File Doesn't Exist

**Solution:**
1. Train the model:
   ```powershell
   python train_brain_tumor_model.py
   ```
2. Wait for training to complete
3. Verify model file exists:
   ```powershell
   dir my_project_folder\*.keras
   ```
4. Restart backend

### Issue 2: Model File in Wrong Location

**Solution:**
- Model should be in: `mri_app/backend/my_project_folder/`
- Check file location:
  ```powershell
  dir my_project_folder\
  ```
- Move model file if needed

### Issue 3: Model File Corrupted

**Solution:**
- Delete corrupted model file
- Retrain the model:
  ```powershell
  python train_brain_tumor_model.py
  ```

### Issue 4: Wrong Model Format

**Solution:**
- Backend supports: `.keras` and `.h5` formats
- If you have a different format, convert it or retrain

## Quick Test

### Test 1: Check Model File
```powershell
cd mri_app_ready_without_model\mri_app\backend
dir my_project_folder\*.keras
```

### Test 2: Check Backend Startup
```powershell
python -m uvicorn app:app --reload --port 8000
```

**Look for:**
- ✅ "Found brain tumor model"
- ✅ "Brain tumor model loaded and warmed up"

### Test 3: Test API Endpoint
```powershell
# In another terminal
curl http://localhost:8000/
```

Should return:
```json
{"message":"MRI Brain Tumor Binary Detection API running..."}
```

## Step-by-Step Fix

### If Model Doesn't Exist:

1. **Download Dataset:**
   - Go to: https://www.kaggle.com/datasets/navoneel/brain-mri-images-for-brain-tumor-detection
   - Download and extract to `brain_tumor_data/`

2. **Train Model:**
   ```powershell
   cd mri_app_ready_without_model\mri_app\backend
   python train_brain_tumor_model.py
   ```

3. **Wait for Training:**
   - Takes 30-60 minutes
   - You'll see progress and final accuracy

4. **Verify Model:**
   ```powershell
   dir my_project_folder\*.keras
   ```

5. **Start Backend:**
   ```powershell
   python -m uvicorn app:app --reload --port 8000
   ```

6. **Check Logs:**
   - Should see "✅ Brain tumor model loaded"

## Alternative: Use Pretrained Model Setup

If you want to skip training and use a ready setup:

```powershell
python setup_pretrained_model.py
```

This will:
- Check if dataset exists
- Train model automatically
- Save model to correct location

## Verify Fix

After fixing, you should see in backend logs:

```
📦 Found brain tumor model: ...\brain_tumor_classifier_best_accuracy.keras
🧩 Model input_shape: (None, 128, 128, 1)
📐 Using IMG_SIZE = [128, 128], CHANNELS = 1
✅ Brain tumor model loaded and warmed up.
Application startup complete.
```

Then try prediction again - it should work!

---

**Most likely fix: Train the model first, then restart backend!** 🚀

