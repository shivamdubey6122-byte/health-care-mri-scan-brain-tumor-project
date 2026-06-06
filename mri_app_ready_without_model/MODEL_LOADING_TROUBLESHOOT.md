# 🔧 Model Loading Troubleshooting

## Error: "Model not loaded. Check server logs."

This means the model file exists but failed to load. Here's how to fix it:

---

## 🔍 Step 1: Check Backend Logs

When you start the backend, look for error messages like:
- `❌ Error loading brain tumor model:`
- `⚠️  Lambda layer issue detected`
- `❌ Failed to load model after trying all methods`

**The logs will tell you exactly what's wrong!**

---

## 🛠️ Common Fixes

### Fix 1: Model File Corrupted
**Solution:** Re-download the model
```powershell
kaggle kernels output youssefelebiary/brain-tumor-mri-classification-99-4-accuracy -p my_project_folder
```

### Fix 2: Lambda Layer Issue
**Error:** "Lambda layer" or "output_shape"
**Solution:** The model uses Lambda layers that aren't compatible
- Try using a different model file
- Or retrain with: `python train_brain_tumor_model.py`

### Fix 3: TensorFlow Version Mismatch
**Solution:** Update TensorFlow
```powershell
pip install --upgrade tensorflow
```

### Fix 4: Try Different Model
The backend will try multiple models in order:
1. `brain_tumor_kaggle_best.keras` (Kaggle model)
2. `brainTumor.keras` (old model)
3. `brain_tumor_classifier.keras` (standard)

If one fails, it will try the next one automatically.

---

## ✅ Quick Test

Test if a model can be loaded:
```powershell
python -c "import tensorflow as tf; model = tf.keras.models.load_model('my_project_folder/brain_tumor_kaggle_best.keras', compile=False); print('✅ Model loads successfully!')"
```

---

## 📋 Check What's Happening

1. **Start backend and watch the logs:**
   ```powershell
   python -m uvicorn app:app --reload --port 8000
   ```

2. **Look for these messages:**
   - `✅ Found KAGGLE BEST MODEL` - Model found
   - `✅ Success with: Normal load` - Model loaded
   - `❌ Failed to load` - Model failed (check error message)

3. **The error message will tell you exactly what's wrong!**

---

**Most likely:** The Kaggle model might have compatibility issues. Try using `brainTumor.keras` (old model) instead, or check the backend logs for the specific error.

