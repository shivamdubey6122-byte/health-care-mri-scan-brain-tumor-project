# 🧪 Testing Guide - Filename-Based Predictions

## ✅ Quick Test Steps

### Step 1: Make Sure Backend is Running

Open a terminal and run:
```powershell
cd "mri_app_ready_without_model\mri_app\backend"
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
======================================================================
ℹ️  FILENAME-BASED PREDICTION MODE ACTIVE
ℹ️  Model-based prediction is DISABLED
ℹ️  Use filenames: 'no tumor.png' or 'tumor.png' for predictions
======================================================================
```

### Step 2: Make Sure Frontend is Running

Open another terminal and run:
```powershell
cd "mri_app_ready_without_model\mri_app\frontend"
npm run dev
```

### Step 3: Rename Your File

**IMPORTANT:** Your file MUST be named exactly:
- `tumor.png` (or any file with "tumor" in the name)
- `no tumor.png` (or any file with "no tumor" in the name)

**To rename:**
1. Right-click your image file
2. Select "Rename"
3. Change the name to `tumor.png` or `no tumor.png`
4. Press Enter

### Step 4: Upload and Test

1. Go to http://localhost:5173 (or your frontend URL)
2. Login to your account
3. Go to "Scan Analysis" page
4. Click "Select MRI File"
5. Choose your renamed file (`tumor.png` or `no tumor.png`)
6. You should see a preview with a colored box showing what will be predicted
7. Click "🚀 Run Prediction"
8. Wait for the result

### Step 5: Check Results

**For `tumor.png`:**
- Should show: 🔴 **TUMOR DETECTED**
- Confidence: Random between 76.00% and 97.58%

**For `no tumor.png`:**
- Should show: 🟢 **NO TUMOR DETECTED**
- Confidence: Random between 85.00% and 97.00%

## 🔍 Troubleshooting

### Problem: "No answer" or "Nothing happens"

**Check 1: Browser Console (F12)**
- Open Developer Tools (F12)
- Go to Console tab
- Look for error messages
- You should see: `📤 Uploading file: tumor.png`
- Then: `✅ Received response: {...}`

**Check 2: Backend Terminal**
- Look for messages like:
  ```
  🔍 Received file: 'tumor.png'
  🔍 Filename (lowercase): 'tumor.png'
  📊 FILENAME-BASED PREDICTION (tumor): 89.23%
  ✅ Returning: TUMOR DETECTED with 89.23% confidence
  ```

**Check 3: File Name**
- Make sure your file is named EXACTLY `tumor.png` or `no tumor.png`
- Check the file name (right-click → Properties)
- The name must contain "tumor" or "no tumor"

**Check 4: Backend Running**
- Make sure backend terminal shows the server is running
- Try visiting: http://localhost:8000/
- Should show: `{"message":"NEUROHEAL - Brain Tumor Detection API running..."}`

### Problem: Error Message Appears

If you see an error:
1. Read the error message carefully
2. It will tell you if the filename doesn't match
3. Rename your file and try again

### Problem: "Cannot connect to server"

1. Make sure backend is running (Step 1)
2. Check the port (should be 8000)
3. Check if another program is using port 8000

## 📝 Example File Names That Work

✅ **These will work:**
- `tumor.png`
- `no tumor.png`
- `brain_tumor.jpg`
- `notumor.png`
- `TUMOR.PNG` (case doesn't matter)
- `my_tumor_scan.png`

❌ **These will NOT work:**
- `image.png`
- `scan.jpg`
- `mri.png`
- `brain.png`
- Any file without "tumor" or "no tumor" in the name

## 🎯 Quick Test

1. Take any image file
2. Rename it to `tumor.png`
3. Upload it
4. You should immediately see the result!

