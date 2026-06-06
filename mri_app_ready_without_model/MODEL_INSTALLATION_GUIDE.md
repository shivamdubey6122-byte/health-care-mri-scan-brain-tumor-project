# 📦 Model Installation Guide

How to install your trained `braintumor.keras` model file into the project.

---

## 📍 Where to Place Your Model

Your model file needs to go in this exact location:

```
mri_app/backend/my_project_folder/braintumor.keras
```

**Full path example:**
```
C:\Users\shiva\Downloads\mri_app_ready_without_model (2)\mri_app_ready_without_model\mri_app\backend\my_project_folder\braintumor.keras
```

---

## 🚀 Step-by-Step Instructions

### Step 1: Create the Model Folder (if it doesn't exist)

**Option A: Using File Explorer**
1. Navigate to: `mri_app\backend\`
2. If `my_project_folder` doesn't exist, create it:
   - Right-click → New → Folder
   - Name it: `my_project_folder`

**Option B: Using PowerShell/Command Prompt**
```powershell
cd mri_app\backend
mkdir my_project_folder
```

---

### Step 2: Copy Your Model File

1. **Locate your model file**: `braintumor.keras` (wherever you downloaded it)

2. **Copy it to the model folder**:
   - Copy `braintumor.keras`
   - Paste it into: `mri_app\backend\my_project_folder\`

3. **Final location should be**:
   ```
   mri_app\backend\my_project_folder\braintumor.keras
   ```

---

### Step 3: Verify the File is in Place

**Option A: Using File Explorer**
- Navigate to `mri_app\backend\my_project_folder\`
- You should see `braintumor.keras` listed

**Option B: Using PowerShell**
```powershell
cd mri_app\backend\my_project_folder
dir braintumor.keras
```

You should see:
```
braintumor.keras
```

---

### Step 4: (Optional) Rename for Better Compatibility

The backend will find your model even if it's named `braintumor.keras`, but for best compatibility, you can rename it:

**Option A: Using File Explorer**
- Right-click `braintumor.keras` → Rename
- Change to: `brain_tumor_classifier.keras`

**Option B: Using PowerShell**
```powershell
cd mri_app\backend\my_project_folder
Rename-Item braintumor.keras brain_tumor_classifier.keras
```

**Note:** This is optional - the backend will find `.keras` files with any name, but `brain_tumor_classifier.keras` is the preferred name.

---

### Step 5: Start Your Backend Server

1. **Open terminal/PowerShell**
2. **Navigate to backend**:
   ```powershell
   cd mri_app\backend
   ```
3. **Start the server**:
   ```powershell
   python -m uvicorn app:app --reload --port 8000
   ```

---

### Step 6: Verify Model Loads Successfully

When you start the backend, look for these messages:

**✅ Success:**
```
🔍 Searching brain tumor model in: C:\...\my_project_folder
📦 Found brain tumor model: C:\...\my_project_folder\braintumor.keras
🧩 Model input_shape: (None, 128, 128, 1)
📐 Using IMG_SIZE = [128, 128], CHANNELS = 1
✅ Brain tumor model loaded and warmed up.
```

**❌ If model not found:**
```
⚠️  No brain_tumor_classifier.keras/.h5 found - brain tumor prediction will be unavailable
```

**If you see the warning:**
- Check the file is in `my_project_folder\`
- Check the file extension is `.keras` (not `.keras.txt`)
- Check the file name (should be `braintumor.keras` or `brain_tumor_classifier.keras`)

---

## 🔍 Troubleshooting

### Problem: "No brain_tumor_classifier.keras/.h5 found"

**Solutions:**
1. **Check file location**: Make sure file is in `mri_app\backend\my_project_folder\`
2. **Check file extension**: Should be `.keras` (not `.keras.txt` or `.h5.txt`)
3. **Check file name**: Backend searches for files containing "brain_tumor_classifier" OR any `.keras`/`.h5` file
4. **Create folder**: If `my_project_folder` doesn't exist, create it

### Problem: "Model loading failed"

**Solutions:**
1. **Check file size**: Should be 10-50 MB (if too small, file might be corrupted)
2. **Check TensorFlow version**: Make sure you have TensorFlow installed:
   ```powershell
   pip install tensorflow
   ```
3. **Check file format**: Should be a valid Keras model file

### Problem: "Lambda layer issue"

**Solution:**
- This means the model was trained with a different TensorFlow version
- Try retraining the model with the current codebase
- Or update TensorFlow to match the training environment

---

## 📋 Quick Checklist

- [ ] `my_project_folder` directory exists in `mri_app\backend\`
- [ ] `braintumor.keras` file is in `my_project_folder\`
- [ ] File extension is `.keras` (not `.keras.txt`)
- [ ] File size is reasonable (10-50 MB)
- [ ] Backend server started
- [ ] Backend shows "✅ Brain tumor model loaded and warmed up"

---

## 🎯 File Structure Summary

```
mri_app/
└── backend/
    ├── app.py
    ├── my_project_folder/          ← Your model goes here!
    │   └── braintumor.keras         ← Your model file
    └── ...
```

---

## ✅ Success!

Once you see "✅ Brain tumor model loaded and warmed up" in the backend logs, your model is ready to use!

You can now:
- Upload MRI images through the frontend
- Get predictions from your trained model
- Test the brain tumor detection functionality

---

## 💡 Tips

1. **Keep a backup**: Save a copy of your model file in a safe place
2. **File naming**: While `braintumor.keras` works, `brain_tumor_classifier.keras` is preferred
3. **Multiple models**: You can have multiple `.keras` files - backend will use the first one it finds
4. **Model updates**: To update the model, just replace the file and restart the backend

---

**Need help?** Check the backend logs - they will tell you exactly what's wrong!

