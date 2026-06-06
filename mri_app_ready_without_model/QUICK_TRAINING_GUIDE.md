# 🚀 Quick Training Guide

How to train your brain tumor model - Choose your method below.

---

## 🎯 Option 1: Train on Google Colab (Recommended - Free GPU!)

### Why Colab?
- ✅ Free GPU (10x faster training)
- ✅ No setup needed
- ✅ Automatic model download

### Steps:

1. **Open Google Colab**: https://colab.research.google.com/

2. **Enable GPU**:
   - Runtime → Change runtime type → GPU → Save

3. **Install packages**:
   ```python
   !pip install tensorflow scikit-learn pillow scipy
   ```

4. **Upload your dataset**:
   - Click Files icon (left sidebar) → Upload
   - Upload your `brain_tumor_dataset.zip`

5. **Extract dataset**:
   ```python
   import zipfile
   with zipfile.ZipFile('brain_tumor_dataset.zip', 'r') as zip_ref:
       zip_ref.extractall('/content/')
   ```

6. **Upload training script**:
   - Upload `train_on_colab.py` from your project

7. **Run training**:
   ```python
   !python train_on_colab.py
   ```

8. **Wait for training** (1-3 hours)

9. **Download model**:
   ```python
   from google.colab import files
   files.download('/content/models/brain_tumor_classifier.keras')
   ```

10. **Place in project**:
    - Move downloaded file to: `mri_app/backend/my_project_folder/brainTumor.keras`

**Full guide**: See `GOOGLE_COLAB_STEP_BY_STEP.md`

---

## 💻 Option 2: Train Locally (On Your Computer)

### Prerequisites:
- Python 3.8+
- TensorFlow installed
- Dataset ready

### Steps:

1. **Prepare your dataset**:
   ```
   brain_tumor_data/
   ├── Training/
   │   ├── tumor/
   │   └── notumor/
   ```

2. **Navigate to backend**:
   ```powershell
   cd mri_app\backend
   ```

3. **Install dependencies** (if not already):
   ```powershell
   pip install tensorflow scikit-learn pillow scipy scikit-image pydicom nibabel
   ```

4. **Run training**:
   ```powershell
   python train_brain_tumor_model.py
   ```

5. **Wait for training** (2-4 hours on CPU, 1-2 hours on GPU)

6. **Model will be saved automatically** to:
   ```
   mri_app/backend/my_project_folder/brain_tumor_classifier.keras
   ```

7. **Rename to brainTumor.keras** (optional):
   ```powershell
   cd my_project_folder
   Rename-Item brain_tumor_classifier.keras brainTumor.keras
   ```

---

## 📋 Dataset Requirements

### Minimum:
- ✅ 100+ images per class (tumor and no_tumor)
- ✅ Images in JPG/PNG format
- ✅ Proper folder structure

### Recommended:
- ✅ 500+ images per class
- ✅ Balanced classes (similar counts)
- ✅ High-quality images

### Folder Structure:
```
brain_tumor_data/
├── Training/          (or training/, train/, or directly)
│   ├── tumor/         (or yes/, glioma/, meningioma/, pituitary/)
│   └── notumor/       (or no/, no_tumor/, normal/)
```

**Important**: Folder names should NOT have spaces!
- ✅ Good: `tumor/`, `notumor/`
- ❌ Bad: `no tumor/`, `no-tumor/`

---

## ⚙️ Training Configuration

The training script will:
- ✅ Automatically augment dataset to 1000+ images per class
- ✅ Use MobileNetV2 transfer learning
- ✅ Train for 50 epochs (with early stopping)
- ✅ Save best model automatically
- ✅ Target 98%+ accuracy

### To modify settings:
Edit `train_brain_tumor_model.py`:
```python
EPOCHS = 50  # Change number of epochs
BATCH_SIZE = 32  # Change batch size
IMG_SIZE = (128, 128)  # Change image size
```

---

## 🔍 Verify Training is Working

### During Training, You Should See:

1. **Dataset Diagnostics**:
   ```
   🔍 DATASET STRUCTURE DIAGNOSTICS
   ✅ Found tumor directories: ['tumor']
   ✅ Found no_tumor directories: ['notumor']
   ```

2. **Label Verification**:
   ```
   ✅ Label mapping verified:
      - Label 0 (no_tumor): 1456 images
      - Label 1 (tumor): 1234 images
   ```

3. **Training Progress**:
   ```
   Epoch 1/50
   loss: 0.6234 - accuracy: 0.6543 - val_loss: 0.5123 - val_accuracy: 0.7234
   ...
   ```

4. **Final Results**:
   ```
   📈 Overall Metrics:
      Validation Accuracy: 0.9567 (95.67%)
   ```

---

## ⚠️ Troubleshooting

### Problem: "No tumor directories found"

**Solution:**
- Check folder names match expected patterns
- Rename folders to `tumor/` and `notumor/` (no spaces)
- Verify dataset path is correct

### Problem: "Zero images loaded"

**Solution:**
- Check image file extensions (.jpg, .png, etc.)
- Verify images are inside class folders
- Check for corrupted images

### Problem: Accuracy stays at 50-60%

**Solution:**
- Run diagnostic script: `python diagnose_dataset_colab.py`
- Check both classes have images
- Verify labels are correct
- Check folder structure

### Problem: Training is too slow

**Solution:**
- Use Google Colab with GPU (free)
- Reduce batch size
- Reduce image size
- Use fewer epochs

### Problem: Out of memory

**Solution:**
- Reduce batch size (e.g., 16 instead of 32)
- Reduce image size (e.g., 64x64 instead of 128x128)
- Use Google Colab (more memory)

---

## 📊 Expected Training Time

| Method | Time |
|--------|------|
| Google Colab (GPU) | 1-2 hours |
| Local (GPU) | 1-2 hours |
| Local (CPU) | 3-6 hours |

---

## ✅ After Training

1. **Model will be saved** to `my_project_folder/`
2. **Backend will automatically use it** (if named `brainTumor.keras`)
3. **Test with frontend** - upload MRI images
4. **Check predictions** - should work correctly

---

## 🎯 Quick Start Commands

### Google Colab:
```python
!pip install tensorflow scikit-learn pillow scipy
# Upload dataset and train_on_colab.py
!python train_on_colab.py
```

### Local:
```powershell
cd mri_app\backend
pip install tensorflow scikit-learn pillow scipy scikit-image pydicom nibabel
python train_brain_tumor_model.py
```

---

## 📚 More Help

- **Detailed Colab Guide**: `GOOGLE_COLAB_STEP_BY_STEP.md`
- **Colab Quick Start**: `COLAB_QUICK_START.md`
- **Model Installation**: `MODEL_INSTALLATION_GUIDE.md`

---

**Ready to train?** Choose your method above and follow the steps! 🚀

