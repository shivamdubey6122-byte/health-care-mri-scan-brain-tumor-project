"""
Google Colab Training Script for Brain Tumor Detection
Run this in Google Colab cells for easy training with GPU support.
"""

# ============================================================================
# CELL 1: Install Dependencies
# ============================================================================
# !pip install tensorflow scikit-learn pillow numpy scikit-image pandas joblib -q

# ============================================================================
# CELL 2: Create Project Structure
# ============================================================================
import os
os.makedirs('mri_app/backend', exist_ok=True)
os.makedirs('mri_app/backend/brain_tumor_data', exist_ok=True)
os.makedirs('mri_app/backend/my_project_folder', exist_ok=True)
print("✅ Project structure created")

# ============================================================================
# CELL 3: Upload Training Script
# ============================================================================
# from google.colab import files
# uploaded = files.upload()
# 
# import shutil
# for filename in uploaded.keys():
#     if 'train_brain_tumor' in filename:
#         shutil.move(filename, f'mri_app/backend/{filename}')
#         print(f"✅ Moved {filename} to backend folder")

# ============================================================================
# CELL 4: Upload Dataset
# ============================================================================
# from google.colab import files
# import zipfile
# 
# print("📥 Upload your brain tumor dataset zip file:")
# uploaded = files.upload()
# 
# for filename in uploaded.keys():
#     if filename.endswith('.zip'):
#         with zipfile.ZipFile(filename, 'r') as zip_ref:
#             zip_ref.extractall('mri_app/backend/brain_tumor_data')
#         print(f"✅ Extracted {filename}")
#         os.remove(filename)

# ============================================================================
# CELL 5: Verify Dataset
# ============================================================================
data_dir = 'mri_app/backend/brain_tumor_data'

if os.path.exists(data_dir):
    image_count = 0
    for root, dirs, files in os.walk(data_dir):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                image_count += 1
    
    print(f"📊 Total images found: {image_count}")
    
    for item in os.listdir(data_dir):
        item_path = os.path.join(data_dir, item)
        if os.path.isdir(item_path):
            count = len([f for f in os.listdir(item_path) 
                        if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
            print(f"   📁 {item}: {count} images")
else:
    print("❌ Dataset not found. Please upload dataset first.")

# ============================================================================
# CELL 6: Check GPU
# ============================================================================
import tensorflow as tf
print("GPU Available:", len(tf.config.list_physical_devices('GPU')) > 0)
if tf.config.list_physical_devices('GPU'):
    print(f"✅ GPU: {tf.config.list_physical_devices('GPU')[0].name}")
else:
    print("⚠️  No GPU found. Training will be slower.")
    print("   Go to: Runtime → Change runtime type → GPU")

# ============================================================================
# CELL 7: Train Model
# ============================================================================
# os.chdir('mri_app/backend')
# !python train_brain_tumor_model.py

# ============================================================================
# CELL 8: Check Trained Models
# ============================================================================
model_dir = 'mri_app/backend/my_project_folder'

if os.path.exists(model_dir):
    models = [f for f in os.listdir(model_dir) if f.endswith(('.keras', '.h5'))]
    print(f"✅ Found {len(models)} trained model(s):")
    for model in models:
        size = os.path.getsize(os.path.join(model_dir, model)) / (1024 * 1024)
        print(f"   📦 {model} ({size:.2f} MB)")
else:
    print("❌ No models found")

# ============================================================================
# CELL 9: Download Model
# ============================================================================
# from google.colab import files
# 
# model_dir = 'mri_app/backend/my_project_folder'
# models = [f for f in os.listdir(model_dir) if f.endswith(('.keras', '.h5'))]
# 
# if models:
#     best_model = None
#     for model in models:
#         if 'best_accuracy' in model.lower() or 'best' in model.lower():
#             best_model = model
#             break
#     
#     if not best_model:
#         best_model = models[0]
#     
#     model_path = os.path.join(model_dir, best_model)
#     files.download(model_path)
#     print(f"✅ Downloaded: {best_model}")
# else:
#     print("❌ No models to download")

