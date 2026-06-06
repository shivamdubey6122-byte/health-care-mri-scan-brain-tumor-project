# 🔧 Troubleshooting: "Prediction failed" Error

## Quick Fixes

### 1. **Check Backend is Running**

**Error:** "Cannot connect to server" or "Failed to fetch"

**Solution:**
```powershell
# In backend directory
cd mri_app_ready_without_model\mri_app\backend
python -m uvicorn app:app --reload --port 8000
```

**Verify:**
- Open: http://localhost:8000
- Should see: `{"message":"MRI Brain Tumor Binary Detection API running..."}`

---

### 2. **Check Model is Loaded**

**Error:** "Model not loaded. Check server logs."

**Solution:**
1. Check backend terminal for errors
2. Verify model file exists:
   ```
   mri_app/backend/my_project_folder/brain_tumor_classifier.keras
   ```
3. If missing, train the model:
   ```powershell
   python train_brain_tumor_model.py
   ```

**Backend logs should show:**
```
✅ Brain tumor model loaded and warmed up.
```

---

### 3. **Check Image Format**

**Error:** "Could not load image" or "Unsupported format"

**Supported formats:**
- ✅ JPG/JPEG
- ✅ PNG
- ✅ DICOM (.dcm)
- ✅ NIfTI (.nii, .nii.gz)

**Solution:**
- Convert image to JPG/PNG if needed
- Ensure file is a valid image (not corrupted)

---

### 4. **Check CORS Settings**

**Error:** CORS error in browser console

**Solution:**
Backend should have CORS enabled (already configured):
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or specific frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**If still having issues:**
- Check backend is running on port 8000
- Check frontend is using correct API URL: `http://127.0.0.1:8000`

---

### 5. **Check Browser Console**

**Steps:**
1. Open browser DevTools (F12)
2. Go to Console tab
3. Look for error messages
4. Check Network tab for failed requests

**Common errors:**
- `Failed to fetch` → Backend not running
- `CORS error` → CORS not configured
- `500 Internal Server Error` → Model not loaded or prediction error
- `400 Bad Request` → Invalid image format

---

## Detailed Debugging

### Step 1: Check Backend Status

```powershell
# Test backend endpoint
curl http://localhost:8000/
# Should return: {"message":"MRI Brain Tumor Binary Detection API running..."}
```

### Step 2: Check Model Loading

**Backend startup logs should show:**
```
🔍 Searching brain tumor model in: ...
📦 Found brain tumor model: ...
🧩 Model input_shape: (None, 128, 128, 1)
📐 Using IMG_SIZE = [128, 128], CHANNELS = 1
✅ Brain tumor model loaded and warmed up.
```

**If you see:**
```
⚠️  No brain_tumor_classifier.keras/.h5 found
```
→ Train the model first!

### Step 3: Test Prediction Endpoint

```powershell
# Test with curl (replace with actual image path)
curl -X POST "http://localhost:8000/predict" -F "file=@test_image.jpg"
```

### Step 4: Check Frontend API URL

**File:** `mri_app/frontend/src/config.js`
```javascript
const API_URL = "http://127.0.0.1:8000";
```

**Make sure:**
- Backend is running on port 8000
- URL matches backend address
- No typos in URL

---

## Common Error Messages & Solutions

### "Cannot connect to server"
- ✅ Backend not running → Start backend
- ✅ Wrong port → Check backend is on port 8000
- ✅ Firewall blocking → Check firewall settings

### "Model not loaded"
- ✅ Model file missing → Train model
- ✅ Model file corrupted → Retrain model
- ✅ Wrong model format → Use .keras or .h5 format

### "Could not load image"
- ✅ Invalid image format → Use JPG/PNG
- ✅ Corrupted file → Try different image
- ✅ File too large → Resize image

### "Server error: 500"
- ✅ Check backend terminal for detailed error
- ✅ Model prediction failed → Check model compatibility
- ✅ Memory issue → Restart backend

### "Server error: 400"
- ✅ Invalid request → Check image format
- ✅ Missing file → Ensure file is selected
- ✅ File size too large → Resize image

---

## Step-by-Step Fix

### If prediction fails, follow these steps:

1. **Check Backend:**
   ```powershell
   # Terminal 1: Backend
   cd mri_app_ready_without_model\mri_app\backend
   python -m uvicorn app:app --reload --port 8000
   ```
   - Should see: "✅ Brain tumor model loaded"
   - Should see: "Application startup complete"

2. **Check Frontend:**
   ```powershell
   # Terminal 2: Frontend
   cd mri_app_ready_without_model\mri_app\frontend
   npm run dev
   ```
   - Should see: "Local: http://localhost:5173"

3. **Check Browser Console:**
   - Open DevTools (F12)
   - Check Console for errors
   - Check Network tab for failed requests

4. **Test with Simple Image:**
   - Use a small JPG/PNG image
   - Ensure image is valid (opens in image viewer)

5. **Check Model:**
   ```powershell
   # Verify model exists
   dir mri_app\backend\my_project_folder\*.keras
   ```

---

## Still Not Working?

### Get Detailed Error Info:

1. **Backend Logs:**
   - Check terminal where backend is running
   - Look for error messages
   - Check for traceback/stack trace

2. **Frontend Console:**
   - Open browser DevTools (F12)
   - Check Console tab
   - Look for red error messages

3. **Network Tab:**
   - Open DevTools → Network tab
   - Try prediction again
   - Click on failed request
   - Check Response tab for error details

### Common Issues:

**Issue:** Model shape mismatch
- **Fix:** Retrain model or check model input shape matches backend expectations

**Issue:** Image preprocessing error
- **Fix:** Ensure image is valid and not corrupted

**Issue:** Memory error
- **Fix:** Use smaller images or restart backend

---

## Quick Test

Run this to test everything:

```powershell
# 1. Start backend
cd mri_app_ready_without_model\mri_app\backend
python -m uvicorn app:app --reload --port 8000

# 2. In another terminal, test endpoint
curl http://localhost:8000/

# 3. Should return: {"message":"MRI Brain Tumor Binary Detection API running..."}
```

If step 2 works, backend is running correctly!

---

## Need More Help?

1. **Check all logs:**
   - Backend terminal
   - Frontend terminal
   - Browser console

2. **Verify setup:**
   - Model file exists
   - Backend running
   - Frontend running
   - Correct ports (8000 for backend, 5173 for frontend)

3. **Try fresh start:**
   - Stop both servers (Ctrl+C)
   - Restart backend
   - Restart frontend
   - Clear browser cache
   - Try again

---

**Most common fix: Make sure backend is running!** 🚀

