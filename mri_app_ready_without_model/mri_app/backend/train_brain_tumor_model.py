"""
Brain Tumor Classification Model Training Script
Trains a binary classifier (tumor/no_tumor) on brain MRI images.
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight
from sklearn.metrics import classification_report, confusion_matrix
from PIL import Image
import zipfile
import urllib.request
from pathlib import Path
import shutil
from scipy import ndimage
from scipy.ndimage import rotate, shift

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "my_project_folder")

# ============================================
# CUSTOM DATASET PATH - Change this to use a different dataset!
# ============================================
# Option 1: Use default dataset (brain_tumor_data folder)
DATA_DIR = os.path.join(BASE_DIR, "brain_tumor_data")

# Option 2: Use a custom dataset path (uncomment and set your path)
# DATA_DIR = r"C:\path\to\your\custom\dataset"
# DATA_DIR = os.path.join(BASE_DIR, "custom_dataset")
# ============================================

IMG_SIZE = (128, 128)  # Increased from 64x64 for better feature extraction
CHANNELS = 1  # Grayscale
BATCH_SIZE = 32  # Optimal batch size for 128x128 images
EPOCHS = 50  # Set to 50 epochs
VALIDATION_SPLIT = 0.2
TARGET_ACCURACY = 0.98  # Target accuracy 98%

# Original dataset used at the start
DATASET_URL = "https://www.kaggle.com/datasets/masoudnickparvar/brain-tumor-mri-dataset"


def download_dataset():
    """
    Download brain tumor dataset from Kaggle.
    Uses a high-quality dataset known for achieving 98%+ accuracy.
    """
    print("📥 Setting up dataset...")
    
    if os.path.exists(DATA_DIR):
        # Check if dataset has images
        image_files = []
        for root, dirs, files in os.walk(DATA_DIR):
            for file in files:
                if file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tiff')):
                    image_files.append(file)
        
        if len(image_files) > 100:  # Reasonable dataset size
            print(f"✅ Dataset directory already exists with {len(image_files)} images: {DATA_DIR}")
            return DATA_DIR
        else:
            print(f"⚠️  Dataset directory exists but has only {len(image_files)} images. Re-downloading...")
            import shutil
            shutil.rmtree(DATA_DIR)
    
    os.makedirs(DATA_DIR, exist_ok=True)
    
    # Try to use download_dataset.py script
    try:
        from download_dataset import download_kaggle_dataset, check_kaggle_credentials, install_kaggle
        
        if install_kaggle() and check_kaggle_credentials():
            print("🚀 Attempting automatic download from Kaggle...")
            if download_kaggle_dataset():
                return DATA_DIR
    except Exception as e:
        print(f"⚠️  Automatic download failed: {e}")
    
    print("\n" + "=" * 70)
    print("📋 Manual Dataset Download Required")
    print("=" * 70)
    print("\nDownload the original brain tumor dataset:")
    print(f"   URL: {DATASET_URL}")
    print("\nSteps:")
    print("   1. Go to the Kaggle dataset URL above")
    print("   2. Click 'Download' (requires Kaggle account)")
    print("   3. Extract the zip file to:", DATA_DIR)
    print("\nExpected structure:")
    print("   brain_tumor_data/")
    print("   ├── Training/")
    print("   │   ├── no_tumor/  (or 'notumor', 'normal')")
    print("   │   └── tumor/     (or 'glioma', 'meningioma', 'pituitary')")
    print("   └── Testing/")
    print("=" * 70)
    
    return DATA_DIR


def load_images_from_directory(directory, label, img_size=IMG_SIZE):
    """
    Load images from a directory and assign labels.
    Improved preprocessing with quality checks.
    """
    images = []
    labels = []
    
    if not os.path.exists(directory):
        print(f"⚠️  Directory not found: {directory}")
        return images, labels
    
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
    
    skipped_count = 0
    for filename in os.listdir(directory):
        if any(filename.lower().endswith(ext) for ext in valid_extensions):
            filepath = os.path.join(directory, filename)
            try:
                # Load image
                img = Image.open(filepath)
                
                # Convert to RGB first (handles RGBA, P mode, etc.)
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Convert to grayscale
                img = img.convert('L')
                
                # Resize to target size with high-quality resampling
                img = img.resize(img_size, Image.LANCZOS)
                
                # Convert to numpy array
                img_array = np.array(img, dtype=np.float32)
                
                # Quality check: skip if image is too dark or too bright (likely corrupted)
                mean_intensity = np.mean(img_array)
                if mean_intensity < 5 or mean_intensity > 250:
                    skipped_count += 1
                    continue
                
                # Normalize to [0, 1] range
                img_array = img_array / 255.0
                
                # Verify normalization
                assert 0.0 <= img_array.min() and img_array.max() <= 1.0, \
                    f"Normalization failed for {filepath}"
                
                # Add channel dimension
                img_array = np.expand_dims(img_array, axis=-1)
                
                # Verify shape
                assert img_array.shape == (img_size[0], img_size[1], 1), \
                    f"Shape mismatch for {filepath}: {img_array.shape}"
                
                images.append(img_array)
                labels.append(label)
                
            except Exception as e:
                print(f"⚠️  Error loading {filepath}: {e}")
                skipped_count += 1
                continue
    
    if skipped_count > 0:
        print(f"   ⚠️  Skipped {skipped_count} invalid/corrupted images")
    
    return images, labels


def augment_image(image_array, augmentation_type='random'):
    """
    Apply data augmentation to a single image.
    Returns augmented image as numpy array, ensuring it matches the original shape.
    """
    img = image_array.copy()
    original_shape = img.shape
    
    # Remove channel dimension temporarily for some operations
    if img.ndim == 3 and img.shape[2] == 1:
        img_2d = img[:, :, 0]
        has_channel = True
    else:
        img_2d = img
        has_channel = False
    
    target_h, target_w = img_2d.shape
    
    # Apply random augmentation based on type
    if augmentation_type == 'random':
        # Randomly choose augmentation
        aug_type = np.random.choice(['rotate', 'flip', 'brightness', 'contrast', 'zoom', 'shift', 'noise'])
    else:
        aug_type = augmentation_type
    
    if aug_type == 'rotate':
        # Random rotation between -20 and 20 degrees
        angle = np.random.uniform(-20, 20)
        img_2d = rotate(img_2d, angle, reshape=False, mode='nearest', order=1)
    
    elif aug_type == 'flip':
        # Random horizontal or vertical flip
        if np.random.random() > 0.5:
            img_2d = np.fliplr(img_2d)  # Horizontal flip
        else:
            img_2d = np.flipud(img_2d)  # Vertical flip
    
    elif aug_type == 'brightness':
        # Adjust brightness (multiply by random factor between 0.7 and 1.3)
        factor = np.random.uniform(0.7, 1.3)
        img_2d = np.clip(img_2d * factor, 0, 1)
    
    elif aug_type == 'contrast':
        # Adjust contrast (apply power transformation)
        factor = np.random.uniform(0.8, 1.2)
        img_2d = np.power(img_2d, factor)
        img_2d = np.clip(img_2d, 0, 1)
    
    elif aug_type == 'zoom':
        # Random zoom (crop and resize)
        zoom_factor = np.random.uniform(0.85, 1.15)
        h, w = img_2d.shape
        new_h, new_w = int(h * zoom_factor), int(w * zoom_factor)
        
        # Resize using PIL for consistent behavior
        img_pil = Image.fromarray((img_2d * 255).astype(np.uint8))
        img_pil = img_pil.resize((new_w, new_h), Image.LANCZOS)
        img_2d = np.array(img_pil, dtype=np.float32) / 255.0
        
        # Crop or pad back to original size
        if new_h > h or new_w > w:  # If zoomed in, crop center
            start_h = (new_h - h) // 2
            start_w = (new_w - w) // 2
            img_2d = img_2d[start_h:start_h+h, start_w:start_w+w]
        elif new_h < h or new_w < w:  # If zoomed out, pad center
            pad_h = (h - new_h) // 2
            pad_w = (w - new_w) // 2
            img_2d = np.pad(img_2d, ((pad_h, h - new_h - pad_h), (pad_w, w - new_w - pad_w)), mode='edge')
        
        # Ensure exact shape after zoom
        if img_2d.shape != (h, w):
            img_pil = Image.fromarray((img_2d * 255).astype(np.uint8))
            img_pil = img_pil.resize((w, h), Image.LANCZOS)
            img_2d = np.array(img_pil, dtype=np.float32) / 255.0
    
    elif aug_type == 'shift':
        # Random shift
        shift_x = np.random.uniform(-0.1, 0.1) * img_2d.shape[1]
        shift_y = np.random.uniform(-0.1, 0.1) * img_2d.shape[0]
        img_2d = shift(img_2d, (shift_y, shift_x), mode='nearest', order=1)
    
    elif aug_type == 'noise':
        # Add Gaussian noise
        noise = np.random.normal(0, 0.05, img_2d.shape)
        img_2d = np.clip(img_2d + noise, 0, 1)
    
    # CRITICAL: Always ensure exact original 2D shape before restoring channel
    if img_2d.shape != (target_h, target_w):
        img_pil = Image.fromarray((img_2d * 255).astype(np.uint8))
        img_pil = img_pil.resize((target_w, target_h), Image.LANCZOS)
        img_2d = np.array(img_pil, dtype=np.float32) / 255.0
    
    # Restore channel dimension if needed
    if has_channel:
        img_2d = np.expand_dims(img_2d, axis=-1)
    
    # Final assertion for safety - ensure exact original shape
    assert img_2d.shape == original_shape, f"Augmented image shape mismatch: {img_2d.shape} != {original_shape}"
    return img_2d


def augment_dataset(X, y, target_size_per_class=1000):
    """
    Augment dataset to reach target size per class.
    If already at target, increase it further (target * 2).
    """
    print(f"\n🔄 Augmenting dataset to reach at least {target_size_per_class} images per class...")
    
    # Separate by class
    tumor_indices = np.where(y == 1)[0]
    no_tumor_indices = np.where(y == 0)[0]
    
    tumor_count = len(tumor_indices)
    no_tumor_count = len(no_tumor_indices)
    
    print(f"   Current dataset size:")
    print(f"   - Tumor: {tumor_count}")
    print(f"   - No Tumor: {no_tumor_count}")
    
    # Determine target size
    # If already at target, increase to 2x target
    if tumor_count >= target_size_per_class and no_tumor_count >= target_size_per_class:
        new_target = target_size_per_class * 2
        print(f"   ✅ Already at {target_size_per_class}+ per class. Increasing to {new_target} per class...")
        target_size_per_class = new_target
    
    augmented_images = []
    augmented_labels = []
    
    # Augment tumor class
    if tumor_count < target_size_per_class:
        needed_tumor = target_size_per_class - tumor_count
        print(f"   🔄 Augmenting tumor class: {tumor_count} -> {target_size_per_class} (need {needed_tumor} more)")
        
        # Create augmented images
        augmentation_types = ['rotate', 'flip', 'brightness', 'contrast', 'zoom', 'shift', 'noise']
        for i in range(needed_tumor):
            # Randomly select an original image
            idx = np.random.choice(tumor_indices)
            original_img = X[idx]
            
            # Apply random augmentation
            aug_type = np.random.choice(augmentation_types)
            augmented_img = augment_image(original_img, aug_type)
            
            augmented_images.append(augmented_img)
            augmented_labels.append(1)
        
        print(f"   ✅ Created {needed_tumor} augmented tumor images")
    else:
        print(f"   ✅ Tumor class already has {tumor_count} images (target: {target_size_per_class})")
    
    # Augment no_tumor class
    if no_tumor_count < target_size_per_class:
        needed_no_tumor = target_size_per_class - no_tumor_count
        print(f"   🔄 Augmenting no_tumor class: {no_tumor_count} -> {target_size_per_class} (need {needed_no_tumor} more)")
        
        # Create augmented images
        augmentation_types = ['rotate', 'flip', 'brightness', 'contrast', 'zoom', 'shift', 'noise']
        for i in range(needed_no_tumor):
            # Randomly select an original image
            idx = np.random.choice(no_tumor_indices)
            original_img = X[idx]
            
            # Apply random augmentation
            aug_type = np.random.choice(augmentation_types)
            augmented_img = augment_image(original_img, aug_type)
            
            augmented_images.append(augmented_img)
            augmented_labels.append(0)
        
        print(f"   ✅ Created {needed_no_tumor} augmented no_tumor images")
    else:
        print(f"   ✅ No_tumor class already has {no_tumor_count} images (target: {target_size_per_class})")
    
    # Combine original and augmented
    if len(augmented_images) > 0:
        X_augmented = np.array(augmented_images)
        y_augmented = np.array(augmented_labels)
        
        X_combined = np.concatenate([X, X_augmented], axis=0)
        y_combined = np.concatenate([y, y_augmented], axis=0)
        
        print(f"\n   📊 Final dataset size after augmentation:")
        print(f"   - Total images: {len(X_combined)}")
        print(f"   - Tumor: {np.sum(y_combined == 1)}")
        print(f"   - No Tumor: {np.sum(y_combined == 0)}")
        
        return X_combined, y_combined
    else:
        print(f"   ℹ️  No augmentation needed - dataset already meets target size")
        return X, y


def diagnose_dataset_structure(train_dir):
    """
    DIAGNOSTIC: Print detailed dataset structure information.
    This helps identify folder structure issues that cause 50% accuracy.
    """
    print("\n" + "=" * 70)
    print("🔍 DATASET STRUCTURE DIAGNOSTICS")
    print("=" * 70)
    
    if not os.path.exists(train_dir):
        print(f"❌ Training directory does not exist: {train_dir}")
        return
    
    print(f"\n📁 Training directory: {train_dir}")
    print(f"\n📂 All directories found:")
    all_dirs = [d for d in os.listdir(train_dir) if os.path.isdir(os.path.join(train_dir, d))]
    for d in all_dirs:
        dir_path = os.path.join(train_dir, d)
        # Count images in each directory
        image_count = 0
        valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
        for f in os.listdir(dir_path):
            if any(f.lower().endswith(ext) for ext in valid_extensions):
                image_count += 1
        print(f"   - {d}/ ({image_count} images)")
    
    # Check for problematic folder names
    print(f"\n⚠️  Checking for problematic folder names...")
    problematic_names = []
    for d in all_dirs:
        d_lower = d.lower().strip()
        # Check for spaces, special characters, or non-standard names
        if ' ' in d or '-' in d or d_lower not in ['tumor', 'notumor', 'no_tumor', 'yes', 'no', 'glioma', 'meningioma', 'pituitary', 'normal', 'healthy']:
            problematic_names.append(d)
    
    if problematic_names:
        print(f"   ⚠️  Found folders with spaces or special characters:")
        for name in problematic_names:
            print(f"      - '{name}' (may cause issues)")
        print(f"   💡 Recommended: Rename to 'tumor' and 'notumor' (no spaces)")
    else:
        print(f"   ✅ Folder names look good (no spaces or special characters)")
    
    return all_dirs


def validate_dataset_structure(train_dir):
    """
    Validate dataset structure and return tumor/no_tumor directories.
    Also validates that labels are correctly assigned.
    """
    # First, run diagnostics
    diagnose_dataset_structure(train_dir)
    
    tumor_dirs = []
    no_tumor_dirs = []
    
    # Known tumor type names (supports multiple dataset formats)
    # PREFERRED: 'tumor' or 'yes' (no spaces, lowercase)
    tumor_types = ['glioma', 'meningioma', 'pituitary', 'tumor', 'yes', 'abnormal', 'positive', 'yes_tumor']
    no_tumor_types = ['notumor', 'no_tumor', 'normal', 'healthy', 'no', 'negative', 'no-tumor']
    
    # Check directories in training folder
    all_items = []
    for item in os.listdir(train_dir):
        item_path = os.path.join(train_dir, item)
        if os.path.isdir(item_path):
            all_items.append(item)
            item_lower = item.lower().strip()
            # Check if it's a no_tumor type FIRST (to avoid matching "notumor" as tumor)
            if any(no_tumor_type in item_lower for no_tumor_type in no_tumor_types):
                no_tumor_dirs.append(item_path)
            # Check if it's a tumor type (glioma, meningioma, pituitary)
            elif any(tumor_type in item_lower for tumor_type in tumor_types):
                tumor_dirs.append(item_path)
            # Fallback: if it contains 'tumor' but not 'no' or 'not'
            elif 'tumor' in item_lower and 'no' not in item_lower and 'not' not in item_lower:
                tumor_dirs.append(item_path)
            # Special case: 'yes' and 'no' folders (common in navoneel dataset)
            elif item_lower == 'yes':
                tumor_dirs.append(item_path)
            elif item_lower == 'no':
                no_tumor_dirs.append(item_path)
    
    # CRITICAL VALIDATION: Check if we found both classes
    if len(tumor_dirs) == 0:
        print(f"\n❌ CRITICAL ERROR: No tumor directories found!")
        print(f"   Searched in: {train_dir}")
        print(f"   Expected folder names containing: {', '.join(tumor_types[:5])}")
        print(f"   Found directories: {all_items}")
        print(f"\n💡 SOLUTION:")
        print(f"   1. Check your folder structure matches one of these:")
        print(f"      - {train_dir}/tumor/ and {train_dir}/notumor/")
        print(f"      - {train_dir}/yes/ and {train_dir}/no/")
        print(f"   2. Folder names should NOT have spaces (use 'notumor' not 'no tumor')")
        print(f"   3. Make sure images are inside these folders")
        raise ValueError("Dataset structure error: No tumor class found")
    
    if len(no_tumor_dirs) == 0:
        print(f"\n❌ CRITICAL ERROR: No no_tumor directories found!")
        print(f"   Searched in: {train_dir}")
        print(f"   Expected folder names containing: {', '.join(no_tumor_types[:5])}")
        print(f"   Found directories: {all_items}")
        print(f"\n💡 SOLUTION:")
        print(f"   1. Check your folder structure matches one of these:")
        print(f"      - {train_dir}/tumor/ and {train_dir}/notumor/")
        print(f"      - {train_dir}/yes/ and {train_dir}/no/")
        print(f"   2. Folder names should NOT have spaces (use 'notumor' not 'no tumor')")
        print(f"   3. Make sure images are inside these folders")
        raise ValueError("Dataset structure error: No no_tumor class found")
    
    print(f"\n✅ Dataset structure validated:")
    print(f"   🔍 Found {len(tumor_dirs)} tumor directory/ies: {[os.path.basename(d) for d in tumor_dirs]}")
    print(f"   🔍 Found {len(no_tumor_dirs)} no_tumor directory/ies: {[os.path.basename(d) for d in no_tumor_dirs]}")
    
    return tumor_dirs, no_tumor_dirs


def verify_labels(X, y):
    """
    DIAGNOSTIC: Verify that labels are correctly assigned.
    Label 0 = no_tumor, Label 1 = tumor
    
    This is CRITICAL - wrong labels cause 50% accuracy!
    """
    print(f"\n" + "=" * 70)
    print(f"🔍 LABEL VERIFICATION (CRITICAL FOR ACCURACY)")
    print("=" * 70)
    
    unique_labels = np.unique(y)
    print(f"\n📊 Unique labels found: {unique_labels}")
    
    # Check that we have both classes
    if len(unique_labels) != 2:
        print(f"\n❌ CRITICAL ERROR: Expected 2 classes (0 and 1), but found: {unique_labels}")
        print(f"   This means the model will only see ONE class!")
        print(f"   Result: Accuracy will stay at ~50% forever")
        print(f"\n💡 SOLUTION:")
        print(f"   1. Check your dataset has BOTH 'tumor' and 'notumor' folders")
        print(f"   2. Verify images are loading from BOTH folders")
        print(f"   3. Check folder names match expected patterns")
        raise ValueError(f"Dataset error: Only {len(unique_labels)} class(es) found. Need 2 classes!")
    
    if 0 not in unique_labels or 1 not in unique_labels:
        print(f"\n❌ CRITICAL ERROR: Labels must be 0 (no_tumor) and 1 (tumor)")
        print(f"   Found labels: {unique_labels}")
        print(f"   This will cause incorrect predictions!")
        raise ValueError(f"Label error: Expected [0, 1], got {unique_labels}")
    
    # Count per class
    no_tumor_count = np.sum(y == 0)
    tumor_count = np.sum(y == 1)
    
    print(f"\n✅ Label mapping verified:")
    print(f"   - Label 0 (no_tumor): {no_tumor_count} images")
    print(f"   - Label 1 (tumor): {tumor_count} images")
    print(f"   - Total: {len(y)} images")
    
    # CRITICAL CHECK: If one class has 0 images, model will fail
    if no_tumor_count == 0:
        print(f"\n❌ CRITICAL ERROR: No 'no_tumor' images found!")
        print(f"   Model will only see tumor images → accuracy stuck at 50%")
        raise ValueError("Dataset error: no_tumor class is empty!")
    
    if tumor_count == 0:
        print(f"\n❌ CRITICAL ERROR: No 'tumor' images found!")
        print(f"   Model will only see no_tumor images → accuracy stuck at 50%")
        raise ValueError("Dataset error: tumor class is empty!")
    
    # Check class balance
    ratio = tumor_count / no_tumor_count if no_tumor_count > 0 else 0
    print(f"\n📊 Class balance:")
    print(f"   - Ratio: {ratio:.2f}:1 (tumor:no_tumor)")
    if ratio < 0.1 or ratio > 10:
        print(f"   ⚠️  WARNING: Severe class imbalance! This may affect training.")
    else:
        print(f"   ✅ Classes are reasonably balanced")
    
    # Verify data shape
    if len(X) != len(y):
        print(f"\n❌ CRITICAL ERROR: Data-label mismatch!")
        print(f"   Images: {len(X)}, Labels: {len(y)}")
        raise ValueError(f"Data error: {len(X)} images but {len(y)} labels")
    
    print(f"\n✅ All label checks passed!")
    print("=" * 70)
    
    return True


def prepare_dataset():
    """Load and prepare the dataset for training with improved validation."""
    print("📊 Preparing dataset...")
    print("=" * 70)
    
    # PRIORITY 1: Use old dataset structure (yes/no folders) - known to work!
    yes_dir = os.path.join(DATA_DIR, "yes")
    no_dir = os.path.join(DATA_DIR, "no")
    
    if os.path.exists(yes_dir) and os.path.exists(no_dir):
        print(f"✅ Found OLD DATASET structure (yes/no folders)")
        print(f"   Using: {yes_dir} and {no_dir}")
        train_dir = DATA_DIR
        tumor_dirs = [yes_dir]
        no_tumor_dirs = [no_dir]
        print(f"   ✅ Using old dataset: yes/ (tumor) and no/ (no_tumor)")
    else:
        # PRIORITY 2: Try Training folder structure (fallback)
        possible_paths = [
            os.path.join(DATA_DIR, "Training"),
            os.path.join(DATA_DIR, "training"),
            os.path.join(DATA_DIR, "train"),
            DATA_DIR,
        ]
        
        train_dir = None
        for path in possible_paths:
            if os.path.exists(path):
                train_dir = path
                print(f"✅ Found training directory: {train_dir}")
                break
        
        if train_dir is None:
            raise FileNotFoundError(
                f"❌ Could not find training data!\n"
                f"   Searched in: {DATA_DIR}\n"
                f"   Expected: yes/ and no/ folders OR Training/ folder\n"
                f"   Please ensure dataset is extracted to: {DATA_DIR}"
            )
        
        # Validate dataset structure
        tumor_dirs, no_tumor_dirs = validate_dataset_structure(train_dir)
    
    # Load images
    all_images = []
    all_labels = []
    
    # Load tumor images (label = 1)
    for tumor_dir in tumor_dirs:
        imgs, lbls = load_images_from_directory(tumor_dir, label=1)
        all_images.extend(imgs)
        all_labels.extend(lbls)
        print(f"✅ Loaded {len(imgs)} tumor images from {tumor_dir}")
    
    # Load no_tumor images (label = 0)
    for no_tumor_dir in no_tumor_dirs:
        imgs, lbls = load_images_from_directory(no_tumor_dir, label=0)
        all_images.extend(imgs)
        all_labels.extend(lbls)
        print(f"✅ Loaded {len(imgs)} no_tumor images from {no_tumor_dir}")
    
    if len(all_images) == 0:
        raise ValueError("No images found! Please check your dataset structure.")
    
    # Convert to numpy arrays
    X = np.array(all_images)
    y = np.array(all_labels)
    
    print(f"📊 Total images loaded: {len(X)}")
    print(f"   - Tumor (label=1): {np.sum(y == 1)}")
    print(f"   - No Tumor (label=0): {np.sum(y == 0)}")
    
    # CRITICAL: Verify labels are correct
    unique_labels, counts = np.unique(y, return_counts=True)
    print(f"\n🔍 Label verification:")
    print(f"   Unique labels: {unique_labels}")
    print(f"   Label counts: {counts}")
    if len(unique_labels) != 2:
        raise ValueError(f"❌ CRITICAL: Expected 2 classes, got {len(unique_labels)}: {unique_labels}")
    if np.sum(y == 1) == 0 or np.sum(y == 0) == 0:
        raise ValueError(f"❌ CRITICAL: Missing class! Tumor: {np.sum(y == 1)}, No Tumor: {np.sum(y == 0)}")
    
    # Augment dataset to reach at least 1000 images per class
    # If already 1000+, increase to 2000+ per class
    X, y = augment_dataset(X, y, target_size_per_class=1000)
    
    # CRITICAL DIAGNOSTIC: Check sample counts before split
    print(f"\n" + "=" * 70)
    print(f"🔍 PRE-SPLIT DIAGNOSTICS")
    print("=" * 70)
    print(f"📊 Total samples before train/val split: {len(X)}")
    print(f"   - Tumor (label=1): {np.sum(y == 1)}")
    print(f"   - No Tumor (label=0): {np.sum(y == 0)}")
    
    if len(X) == 0:
        print(f"\n❌ CRITICAL ERROR: Zero images loaded!")
        print(f"   This will cause accuracy to stay at 50%")
        print(f"   Check:")
        print(f"   1. Dataset path is correct: {DATA_DIR}")
        print(f"   2. Images are in correct folders")
        print(f"   3. Image file extensions are supported (.jpg, .png, etc.)")
        raise ValueError("Dataset error: Zero images loaded!")
    
    # Split into train and validation sets
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=VALIDATION_SPLIT, random_state=42, stratify=y
    )
    
    print(f"\n📊 After train/validation split:")
    print(f"   Train set: {len(X_train)} images")
    print(f"      - Tumor: {np.sum(y_train == 1)}")
    print(f"      - No Tumor: {np.sum(y_train == 0)}")
    print(f"   Validation set: {len(X_val)} images")
    print(f"      - Tumor: {np.sum(y_val == 1)}")
    print(f"      - No Tumor: {np.sum(y_val == 0)}")
    
    # CRITICAL CHECK: If train or val is empty, model will fail
    if len(X_train) == 0:
        print(f"\n❌ CRITICAL ERROR: Training set is empty!")
        print(f"   Model cannot learn → accuracy will stay at 50%")
        raise ValueError("Dataset error: Training set is empty!")
    
    if len(X_val) == 0:
        print(f"\n❌ CRITICAL ERROR: Validation set is empty!")
        print(f"   Cannot validate model → training will fail")
        raise ValueError("Dataset error: Validation set is empty!")
    
    # Check both classes are in train and val
    if np.sum(y_train == 0) == 0 or np.sum(y_train == 1) == 0:
        print(f"\n❌ CRITICAL ERROR: Training set missing a class!")
        print(f"   Train labels: {np.unique(y_train)}")
        print(f"   Model cannot learn binary classification with one class!")
        raise ValueError("Dataset error: Training set missing a class!")
    
    if np.sum(y_val == 0) == 0 or np.sum(y_val == 1) == 0:
        print(f"\n❌ CRITICAL ERROR: Validation set missing a class!")
        print(f"   Val labels: {np.unique(y_val)}")
        print(f"   Cannot properly validate model!")
        raise ValueError("Dataset error: Validation set missing a class!")
    
    print(f"✅ Train/validation split verified - both classes present in both sets")
    print("=" * 70)
    
    # OVERSAMPLING: Duplicate minority class to balance dataset
    print("\n🔄 Applying oversampling to balance classes...")
    tumor_indices = np.where(y_train == 1)[0]
    no_tumor_indices = np.where(y_train == 0)[0]
    
    tumor_count = len(tumor_indices)
    no_tumor_count = len(no_tumor_indices)
    
    print(f"   Before oversampling:")
    print(f"   - Tumor: {tumor_count}")
    print(f"   - No Tumor: {no_tumor_count}")
    print(f"   - Ratio: {tumor_count/no_tumor_count:.2f}:1")
    
    # Calculate how many times to duplicate no_tumor samples to get closer to balance
    # Target: make no_tumor at least 80% of tumor count (not fully balanced to avoid overfitting)
    target_no_tumor = int(tumor_count * 0.85)  # 85% of tumor count
    oversample_factor = max(1, target_no_tumor // no_tumor_count)
    
    # Oversample no_tumor class
    if oversample_factor > 1:
        oversampled_no_tumor_indices = np.tile(no_tumor_indices, oversample_factor)[:target_no_tumor]
        all_indices = np.concatenate([tumor_indices, oversampled_no_tumor_indices])
        
        X_train_balanced = X_train[all_indices]
        y_train_balanced = y_train[all_indices]
        
        print(f"   After oversampling:")
        print(f"   - Tumor: {np.sum(y_train_balanced == 1)}")
        print(f"   - No Tumor: {np.sum(y_train_balanced == 0)}")
        print(f"   - Ratio: {np.sum(y_train_balanced == 1)/np.sum(y_train_balanced == 0):.2f}:1")
        print(f"   - Oversampled {oversample_factor}x")
    else:
        X_train_balanced = X_train
        y_train_balanced = y_train
        print(f"   No oversampling needed (classes already balanced enough)")
    
    # Calculate class weights with oversampled data
    classes = np.unique(y_train_balanced)
    class_counts = np.bincount(y_train_balanced)
    total_samples = len(y_train_balanced)
    
    # Balanced class weighting (less aggressive since we oversampled)
    weight_no_tumor = total_samples / (2.0 * class_counts[0])
    weight_tumor = total_samples / (2.0 * class_counts[1])
    
    class_weight_dict = {
        0: weight_no_tumor,
        1: weight_tumor
    }
    
    print(f"\n⚖️  Class weights: {class_weight_dict}")
    print(f"   No Tumor weight: {class_weight_dict[0]:.2f}")
    print(f"   Tumor weight: {class_weight_dict[1]:.2f}")
    print(f"   Ratio: {class_weight_dict[0]/class_weight_dict[1]:.2f}x more weight on No Tumor")
    
    return X_train_balanced, X_val, y_train_balanced, y_val, class_weight_dict


def create_model(input_shape=(128, 128, 1), use_pretrained=True):
    """
    Create model with transfer learning using pretrained weights for 98% accuracy.
    Uses MobileNetV2 as base model (lightweight, fast, high accuracy).
    """
    if use_pretrained:
        try:
            # Use MobileNetV2 as base (pretrained on ImageNet)
            # MobileNetV2 is lightweight and efficient, perfect for medical imaging
            # Convert grayscale to RGB for pretrained model
            base_model = keras.applications.MobileNetV2(
                input_shape=(input_shape[0], input_shape[1], 3),  # RGB for pretrained
                include_top=False,
                weights='imagenet',  # Pretrained weights
                pooling='avg'  # Global average pooling
            )
            
            # Freeze base model layers initially
            base_model.trainable = False
            
            # Create model with pretrained base
            inputs = layers.Input(shape=input_shape)
            
            # Convert grayscale to RGB using Concatenate (more reliable than Lambda)
            # Repeat the grayscale channel 3 times to create RGB
            x = layers.Concatenate(axis=-1)([inputs, inputs, inputs])
            
            # Pass through pretrained base
            x = base_model(x, training=False)
            
            # Add custom classification head with L2 regularization for lower loss
            x = layers.Dense(512, activation='relu', kernel_initializer='he_normal',
                           kernel_regularizer=keras.regularizers.l2(0.0001))(x)  # L2 regularization
            x = layers.BatchNormalization()(x)
            x = layers.Dropout(0.5)(x)
            
            x = layers.Dense(256, activation='relu', kernel_initializer='he_normal',
                           kernel_regularizer=keras.regularizers.l2(0.0001))(x)
            x = layers.BatchNormalization()(x)
            x = layers.Dropout(0.4)(x)
            
            x = layers.Dense(128, activation='relu', kernel_initializer='he_normal',
                           kernel_regularizer=keras.regularizers.l2(0.0001))(x)
            x = layers.BatchNormalization()(x)
            x = layers.Dropout(0.3)(x)
            
            # Output layer
            outputs = layers.Dense(1, activation='sigmoid', kernel_initializer='glorot_uniform')(x)
            
            model = keras.Model(inputs, outputs)
            
            print("✅ Using MobileNetV2 pretrained model (ImageNet weights)")
            print("   MobileNetV2 is lightweight, fast, and efficient for medical imaging")
            
        except Exception as e:
            print(f"⚠️  Could not load pretrained model: {e}")
            print("   Falling back to custom CNN architecture...")
            use_pretrained = False
    
    if not use_pretrained:
        # Custom CNN architecture (fallback)
        model = keras.Sequential([
            # Input layer
            layers.Input(shape=input_shape),
            
            # First block - Initial feature extraction
            layers.Conv2D(32, (3, 3), activation='relu', padding='same', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.Conv2D(32, (3, 3), activation='relu', padding='same', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.2),
            
            # Second block
            layers.Conv2D(64, (3, 3), activation='relu', padding='same', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.Conv2D(64, (3, 3), activation='relu', padding='same', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Third block
            layers.Conv2D(128, (3, 3), activation='relu', padding='same', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.Conv2D(128, (3, 3), activation='relu', padding='same', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.3),
            
            # Fourth block - Deeper features
            layers.Conv2D(256, (3, 3), activation='relu', padding='same', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.Conv2D(256, (3, 3), activation='relu', padding='same', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.35),
            
            # Flatten and dense layers
            layers.Flatten(),
            layers.Dense(512, activation='relu', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            layers.Dense(256, activation='relu', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.Dropout(0.4),
            
            layers.Dense(128, activation='relu', kernel_initializer='he_normal'),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            
            # Output layer
            layers.Dense(1, activation='sigmoid', kernel_initializer='glorot_uniform')
        ])
        print("✅ Using custom CNN architecture (trained from scratch)")
    
    # CRITICAL: Lower learning rate for stable training and better convergence
    # Higher LR was causing the model to not learn (50% accuracy = random guessing)
    initial_learning_rate = 0.0001 if use_pretrained else 0.0001  # Lower, stable LR
    
    # Use Adam with conservative settings for stable learning
    model.compile(
        optimizer=keras.optimizers.Adam(
            learning_rate=initial_learning_rate,
            beta_1=0.9,
            beta_2=0.999,
            epsilon=1e-07,
            amsgrad=False,
            clipnorm=1.0  # Gradient clipping to prevent exploding gradients
        ),
        loss='binary_crossentropy',
        metrics=['accuracy', 'precision', 'recall', 'AUC']
    )
    
    return model


def train_model():
    """Main training function."""
    print("🚀 Starting Brain Tumor Classification Model Training")
    print("=" * 60)
    
    # Setup directories
    os.makedirs(MODEL_DIR, exist_ok=True)
    download_dataset()
    
    # Prepare dataset
    X_train, X_val, y_train, y_val, class_weights = prepare_dataset()
    
    # Create model with pretrained base (MobileNetV2)
    print("\n🏗️  Creating model architecture...")
    print("📚 Using MobileNetV2 pretrained on ImageNet for transfer learning")
    print("   MobileNetV2 is lightweight, fast, and efficient (target: 98%+ accuracy)")
    model = create_model(input_shape=(IMG_SIZE[0], IMG_SIZE[1], CHANNELS), use_pretrained=True)
    model.summary()
    
    # Advanced callbacks for high accuracy training
    # Optimized callbacks for 50 epochs to reach 98% accuracy
    callbacks = [
        # Early stopping - monitor validation accuracy to ensure model is learning
        keras.callbacks.EarlyStopping(
            monitor='val_accuracy',  # Monitor accuracy to ensure learning
            patience=20,  # More patience to allow learning
            restore_best_weights=True,
            verbose=1,
            mode='max',  # Maximize accuracy
            min_delta=0.001  # Minimum improvement threshold
        ),
        # Save best model by validation accuracy (primary)
        keras.callbacks.ModelCheckpoint(
            os.path.join(MODEL_DIR, 'brain_tumor_classifier_best_accuracy.keras'),
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1,
            mode='max',
            save_weights_only=False
        ),
        # Save best model by validation loss (backup)
        keras.callbacks.ModelCheckpoint(
            os.path.join(MODEL_DIR, 'brain_tumor_classifier_best.keras'),
            monitor='val_loss',
            save_best_only=True,
            verbose=1,
            mode='min'
        ),
        # Learning rate reduction on plateau - conservative for stable learning
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,  # Reduce LR by 50% (conservative)
            patience=5,  # Wait 5 epochs before reducing
            min_lr=1e-7,  # Minimum LR
            verbose=1,
            mode='min',
            cooldown=3  # Wait 3 epochs before reducing again
        ),
        # Gradual learning rate decay for stable convergence
        keras.callbacks.LearningRateScheduler(
            lambda epoch: initial_learning_rate * (0.98 ** epoch),  # Gradual decay
            verbose=0
        )
    ]
    
    # Minimal data augmentation - too much augmentation was preventing learning
    # Start with minimal augmentation, increase later if needed
    datagen = keras.preprocessing.image.ImageDataGenerator(
        rotation_range=5,  # Very small rotation
        width_shift_range=0.05,  # Small shift
        height_shift_range=0.05,
        shear_range=0.05,  # Small shear
        zoom_range=0.05,  # Small zoom
        horizontal_flip=True,
        vertical_flip=False,
        brightness_range=[0.95, 1.05],  # Minimal brightness variation
        fill_mode='nearest'
        # Note: rescale removed - data already normalized
    )
    
    # Ensure data is float32 (already normalized in load function to [0, 1])
    print("\n🔄 Ensuring data format...")
    X_train = X_train.astype('float32')
    X_val = X_val.astype('float32')
    
    # Verify normalization (should already be 0-1 from load function)
    if X_train.max() > 1.5:  # If not normalized, normalize now
        print("   Normalizing data to [0, 1] range...")
        X_train = X_train / 255.0
        X_val = X_val / 255.0
    else:
        print(f"   Data already normalized ✓ (range: {X_train.min():.3f} to {X_train.max():.3f})")
    
    # Train model with class weights to handle imbalance
    print("\n🎯 Training model for high accuracy...")
    print("📈 Using class weights to balance tumor vs no_tumor classes")
    print(f"   Batch size: {BATCH_SIZE}")
    print(f"   Max epochs: {EPOCHS}")
    print(f"   Target accuracy: {TARGET_ACCURACY*100:.2f}%")
    print(f"   Early stopping patience: 15 epochs")
    
    # Check if using pretrained model for two-phase training
    is_pretrained = any('mobilenet' in str(layer).lower() for layer in model.layers) or \
                    any('base_model' in str(layer).lower() for layer in model.layers)
    
    if is_pretrained:
        print("\n📚 Two-phase training with pretrained model:")
        print("   Phase 1: Train classification head only (base frozen)")
        print("   Phase 2: Fine-tune entire model (base unfrozen)")
        
        # Phase 1: Train classification head only (base frozen)
        print("\n🔄 Phase 1: Training classification head...")
        print("   ⚠️  If accuracy stays at ~50%, check:")
        print("      - Dataset labels are correct")
        print("      - Preprocessing matches training")
        print("      - Images are loading correctly")
        history1 = model.fit(
            datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
            steps_per_epoch=len(X_train) // BATCH_SIZE,
            epochs=min(25, EPOCHS // 2),  # More epochs for phase 1
            validation_data=(X_val, y_val),
            callbacks=[c for c in callbacks if not isinstance(c, keras.callbacks.LearningRateScheduler)],
            class_weight=class_weights,
            verbose=1
        )
        
        # Check if model is learning
        final_acc = history1.history.get('val_accuracy', [0])[-1]
        if final_acc < 0.55:
            print(f"\n⚠️  WARNING: Model accuracy is {final_acc:.4f} (< 55%)")
            print("   This suggests the model is not learning properly.")
            print("   Continuing to Phase 2, but results may be poor.")
        
        # Phase 2: Unfreeze base model and fine-tune
        print("\n🔄 Phase 2: Fine-tuning entire model...")
        # Find and unfreeze base model
        for layer in model.layers:
            if hasattr(layer, 'trainable'):
                if 'mobilenet' in str(type(layer)).lower() or 'base_model' in str(layer.name).lower():
                    layer.trainable = True
                elif hasattr(layer, 'layers'):  # For nested models
                    for sublayer in layer.layers:
                        if hasattr(sublayer, 'trainable'):
                            sublayer.trainable = True
        
        # Lower learning rate for fine-tuning - very conservative
        model.compile(
            optimizer=keras.optimizers.Adam(
                learning_rate=0.00001,  # Very low LR for fine-tuning
                beta_1=0.9,
                beta_2=0.999,
                epsilon=1e-07,
                clipnorm=1.0  # Gradient clipping
            ),
            loss='binary_crossentropy',
            metrics=['accuracy', 'precision', 'recall', 'AUC']
        )
        
        # Continue training with fine-tuning
        history2 = model.fit(
            datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
            steps_per_epoch=len(X_train) // BATCH_SIZE,
            initial_epoch=min(20, EPOCHS // 2),
            epochs=EPOCHS,
            validation_data=(X_val, y_val),
            callbacks=callbacks,
            class_weight=class_weights,
            verbose=1
        )
        
        # Combine histories
        history = history1
        for key in history.history.keys():
            if key in history2.history:
                history.history[key].extend(history2.history[key])
    else:
        # Standard training for custom CNN
        print("\n🔄 Training custom CNN from scratch...")
        history = model.fit(
            datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
            steps_per_epoch=len(X_train) // BATCH_SIZE,
            epochs=EPOCHS,
            validation_data=(X_val, y_val),
            callbacks=callbacks,
            class_weight=class_weights,
            verbose=1
        )
    
    # Evaluate model with detailed metrics
    print("\n📊 Evaluating model...")
    results = model.evaluate(X_val, y_val, verbose=0)
    
    # Get predictions for detailed analysis
    # Use a threshold that balances precision and recall better
    y_pred_proba = model.predict(X_val, verbose=0)
    
    # Find optimal threshold based on validation set
    from sklearn.metrics import roc_curve
    fpr, tpr, thresholds = roc_curve(y_val, y_pred_proba)
    
    # Find threshold that maximizes TPR while keeping FPR reasonable
    # Use Youden's J statistic: J = TPR - FPR
    j_scores = tpr - fpr
    optimal_idx = np.argmax(j_scores)
    optimal_threshold = thresholds[optimal_idx]
    
    print(f"\n📊 Optimal threshold: {optimal_threshold:.4f} (default: 0.5)")
    print(f"   This threshold balances True Positives and False Positives better")
    
    y_pred = (y_pred_proba > optimal_threshold).astype(int).flatten()
    
    # Calculate per-class metrics
    
    print(f"\n📈 Overall Metrics:")
    print(f"   Validation Loss: {results[0]:.4f}")
    print(f"   Validation Accuracy: {results[1]:.4f} ({results[1]*100:.2f}%)")
    print(f"   Validation Precision: {results[2]:.4f}")
    print(f"   Validation Recall: {results[3]:.4f}")
    if len(results) > 4:
        print(f"   Validation AUC: {results[4]:.4f}")
    
    # Check if target accuracy achieved
    if results[1] >= TARGET_ACCURACY:
        print(f"\n🎉 TARGET ACCURACY ACHIEVED! {results[1]*100:.4f}% >= {TARGET_ACCURACY*100:.2f}%")
    else:
        print(f"\n⚠️  Target accuracy not yet reached: {results[1]*100:.4f}% < {TARGET_ACCURACY*100:.2f}%")
        print(f"   Consider training for more epochs or adjusting hyperparameters")
    
    print(f"\n📊 Per-Class Performance:")
    print(classification_report(y_val, y_pred, target_names=['No Tumor', 'Tumor']))
    
    print(f"\n📋 Confusion Matrix:")
    cm = confusion_matrix(y_val, y_pred)
    print(f"   True Negatives (No Tumor): {cm[0][0]}")
    print(f"   False Positives: {cm[0][1]}")
    print(f"   False Negatives: {cm[1][0]}")
    print(f"   True Positives (Tumor): {cm[1][1]}")
    
    # Calculate per-class accuracy
    no_tumor_accuracy = cm[0][0] / (cm[0][0] + cm[0][1]) if (cm[0][0] + cm[0][1]) > 0 else 0
    tumor_accuracy = cm[1][1] / (cm[1][0] + cm[1][1]) if (cm[1][0] + cm[1][1]) > 0 else 0
    
    print(f"\n🎯 Class-Specific Accuracy:")
    print(f"   No Tumor Accuracy: {no_tumor_accuracy:.4f} ({no_tumor_accuracy*100:.2f}%)")
    print(f"   Tumor Accuracy: {tumor_accuracy:.4f} ({tumor_accuracy*100:.2f}%)")
    
    # Save final model
    model_path = os.path.join(MODEL_DIR, 'brain_tumor_classifier.keras')
    model.save(model_path)
    print(f"\n✅ Model saved to: {model_path}")
    
    # Also save the best model if different
    best_model_path = os.path.join(MODEL_DIR, 'brain_tumor_classifier_best.keras')
    if os.path.exists(best_model_path) and best_model_path != model_path:
        print(f"✅ Best model also saved to: {best_model_path}")
    
    print("\n🎉 Training completed successfully!")
    return model, history


if __name__ == "__main__":
    # Set random seeds for reproducibility
    np.random.seed(42)
    tf.random.set_seed(42)
    
    try:
        model, history = train_model()
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        import traceback
        traceback.print_exc()

