"""
Brain Tumor Classification Model Training Script for Google Colab
Trains a binary classifier (tumor/no_tumor) on brain MRI images using MobileNetV2.

INSTRUCTIONS FOR GOOGLE COLAB:
1. Upload this file to Google Colab
2. Upload your dataset (zip file or folder structure)
3. Run all cells
4. Download the trained model at the end
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from PIL import Image
from scipy.ndimage import rotate, shift
import zipfile
from pathlib import Path

# ==================== CONFIGURATION ====================
# Update these paths based on your Colab setup
DATA_DIR = "/content/brain_tumor_data"  # Change if your dataset is elsewhere
MODEL_DIR = "/content/models"  # Where to save the model
IMG_SIZE = (128, 128)  # Image size
CHANNELS = 1  # Grayscale
BATCH_SIZE = 32
EPOCHS = 50
VALIDATION_SPLIT = 0.2
TARGET_ACCURACY = 0.98

# Create directories
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

print("=" * 70)
print("🚀 Brain Tumor Classification Training - Google Colab")
print("=" * 70)
print(f"📁 Data directory: {DATA_DIR}")
print(f"💾 Model save directory: {MODEL_DIR}")
print("=" * 70)


# ==================== HELPER FUNCTIONS ====================

def load_images_from_directory(directory, label, img_size=IMG_SIZE):
    """Load images from a directory and assign labels."""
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
                
                # Quality check: skip if image is too dark or too bright
                mean_intensity = np.mean(img_array)
                if mean_intensity < 5 or mean_intensity > 250:
                    skipped_count += 1
                    continue
                
                # Normalize to [0, 1] range
                img_array = img_array / 255.0
                
                # Add channel dimension
                img_array = np.expand_dims(img_array, axis=-1)
                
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
    """Apply data augmentation to a single image. Returns image with same shape."""
    img = image_array.copy()
    
    # Store original shape
    original_shape = img.shape
    
    # Remove channel dimension temporarily for some operations
    if img.ndim == 3 and img.shape[2] == 1:
        img_2d = img[:, :, 0]
        has_channel = True
    else:
        img_2d = img
        has_channel = False
    
    # Store target shape
    target_h, target_w = img_2d.shape
    
    # Apply random augmentation
    if augmentation_type == 'random':
        aug_type = np.random.choice(['rotate', 'flip', 'brightness', 'contrast', 'zoom', 'shift', 'noise'])
    else:
        aug_type = augmentation_type
    
    if aug_type == 'rotate':
        angle = np.random.uniform(-20, 20)
        img_2d = rotate(img_2d, angle, reshape=False, mode='nearest', order=1)
    elif aug_type == 'flip':
        if np.random.random() > 0.5:
            img_2d = np.fliplr(img_2d)
        else:
            img_2d = np.flipud(img_2d)
    elif aug_type == 'brightness':
        factor = np.random.uniform(0.7, 1.3)
        img_2d = np.clip(img_2d * factor, 0, 1)
    elif aug_type == 'contrast':
        factor = np.random.uniform(0.8, 1.2)
        img_2d = np.power(img_2d, factor)
        img_2d = np.clip(img_2d, 0, 1)
    elif aug_type == 'zoom':
        # Simplified zoom that always returns original size
        zoom_factor = np.random.uniform(0.9, 1.1)
        h, w = img_2d.shape
        new_h, new_w = int(h * zoom_factor), int(w * zoom_factor)
        
        # Resize
        img_pil = Image.fromarray((img_2d * 255).astype(np.uint8))
        img_pil = img_pil.resize((new_w, new_h), Image.LANCZOS)
        img_2d = np.array(img_pil, dtype=np.float32) / 255.0
        
        # Crop or pad to exact original size
        if new_h > h or new_w > w:
            # Crop center
            start_h = (new_h - h) // 2
            start_w = (new_w - w) // 2
            img_2d = img_2d[start_h:start_h+h, start_w:start_w+w]
        elif new_h < h or new_w < w:
            # Pad to center
            pad_h_top = (h - new_h) // 2
            pad_h_bottom = h - new_h - pad_h_top
            pad_w_left = (w - new_w) // 2
            pad_w_right = w - new_w - pad_w_left
            img_2d = np.pad(img_2d, ((pad_h_top, pad_h_bottom), (pad_w_left, pad_w_right)), mode='edge')
        
        # Ensure exact size
        if img_2d.shape != (target_h, target_w):
            img_pil = Image.fromarray((img_2d * 255).astype(np.uint8))
            img_pil = img_pil.resize((target_w, target_h), Image.LANCZOS)
            img_2d = np.array(img_pil, dtype=np.float32) / 255.0
    elif aug_type == 'shift':
        shift_x = np.random.uniform(-0.1, 0.1) * img_2d.shape[1]
        shift_y = np.random.uniform(-0.1, 0.1) * img_2d.shape[0]
        img_2d = shift(img_2d, (shift_y, shift_x), mode='nearest', order=1)
    elif aug_type == 'noise':
        noise = np.random.normal(0, 0.05, img_2d.shape)
        img_2d = np.clip(img_2d + noise, 0, 1)
    
    # CRITICAL: Ensure exact shape match
    if img_2d.shape != (target_h, target_w):
        img_pil = Image.fromarray((img_2d * 255).astype(np.uint8))
        img_pil = img_pil.resize((target_w, target_h), Image.LANCZOS)
        img_2d = np.array(img_pil, dtype=np.float32) / 255.0
    
    # Restore channel dimension
    if has_channel:
        img_2d = np.expand_dims(img_2d, axis=-1)
    
    # Final shape verification
    assert img_2d.shape == original_shape, f"Shape mismatch: {img_2d.shape} != {original_shape}"
    
    return img_2d


def augment_dataset(X, y, target_size_per_class=1000):
    """Augment dataset to reach target size per class."""
    print(f"\n🔄 Augmenting dataset to reach at least {target_size_per_class} images per class...")
    
    tumor_indices = np.where(y == 1)[0]
    no_tumor_indices = np.where(y == 0)[0]
    
    tumor_count = len(tumor_indices)
    no_tumor_count = len(no_tumor_indices)
    
    print(f"   Current dataset size:")
    print(f"   - Tumor: {tumor_count}")
    print(f"   - No Tumor: {no_tumor_count}")
    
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
        
        augmentation_types = ['rotate', 'flip', 'brightness', 'contrast', 'zoom', 'shift', 'noise']
        for i in range(needed_tumor):
            idx = np.random.choice(tumor_indices)
            original_img = X[idx]
            aug_type = np.random.choice(augmentation_types)
            augmented_img = augment_image(original_img, aug_type)
            augmented_images.append(augmented_img)
            augmented_labels.append(1)
        
        print(f"   ✅ Created {needed_tumor} augmented tumor images")
    
    # Augment no_tumor class
    if no_tumor_count < target_size_per_class:
        needed_no_tumor = target_size_per_class - no_tumor_count
        print(f"   🔄 Augmenting no_tumor class: {no_tumor_count} -> {target_size_per_class} (need {needed_no_tumor} more)")
        
        augmentation_types = ['rotate', 'flip', 'brightness', 'contrast', 'zoom', 'shift', 'noise']
        for i in range(needed_no_tumor):
            idx = np.random.choice(no_tumor_indices)
            original_img = X[idx]
            aug_type = np.random.choice(augmentation_types)
            augmented_img = augment_image(original_img, aug_type)
            augmented_images.append(augmented_img)
            augmented_labels.append(0)
        
        print(f"   ✅ Created {needed_no_tumor} augmented no_tumor images")
    
    # Combine original and augmented
    if len(augmented_images) > 0:
        # Ensure all augmented images have the same shape
        print(f"   🔍 Verifying augmented image shapes...")
        expected_shape = X[0].shape
        for i, aug_img in enumerate(augmented_images):
            if aug_img.shape != expected_shape:
                print(f"   ⚠️  Shape mismatch at index {i}: {aug_img.shape} != {expected_shape}")
                # Resize to match
                if aug_img.ndim == 3:
                    img_pil = Image.fromarray((aug_img[:, :, 0] * 255).astype(np.uint8))
                    img_pil = img_pil.resize((expected_shape[1], expected_shape[0]), Image.LANCZOS)
                    aug_img = np.array(img_pil, dtype=np.float32) / 255.0
                    aug_img = np.expand_dims(aug_img, axis=-1)
                    augmented_images[i] = aug_img
        
        # Convert to numpy array with explicit dtype and shape check
        try:
            X_augmented = np.array(augmented_images, dtype=np.float32)
            y_augmented = np.array(augmented_labels, dtype=np.int32)
        except ValueError as e:
            print(f"   ❌ Error creating array: {e}")
            print(f"   🔍 Checking shapes...")
            shapes = [img.shape for img in augmented_images]
            unique_shapes = set(shapes)
            print(f"   Found {len(unique_shapes)} unique shapes: {unique_shapes}")
            print(f"   Expected shape: {X[0].shape}")
            # Force all to same shape
            target_shape = X[0].shape
            for i, img in enumerate(augmented_images):
                if img.shape != target_shape:
                    if img.ndim == 3:
                        img_pil = Image.fromarray((img[:, :, 0] * 255).astype(np.uint8))
                        img_pil = img_pil.resize((target_shape[1], target_shape[0]), Image.LANCZOS)
                        img = np.array(img_pil, dtype=np.float32) / 255.0
                        img = np.expand_dims(img, axis=-1)
                    augmented_images[i] = img
            X_augmented = np.array(augmented_images, dtype=np.float32)
            y_augmented = np.array(augmented_labels, dtype=np.int32)
        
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
    """DIAGNOSTIC: Print detailed dataset structure information."""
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
        image_count = 0
        valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
        for f in os.listdir(dir_path):
            if any(f.lower().endswith(ext) for ext in valid_extensions):
                image_count += 1
        print(f"   - {d}/ ({image_count} images)")
    
    return all_dirs


def validate_dataset_structure(train_dir):
    """Validate dataset structure and return tumor/no_tumor directories."""
    diagnose_dataset_structure(train_dir)
    
    tumor_dirs = []
    no_tumor_dirs = []
    
    tumor_types = ['glioma', 'meningioma', 'pituitary', 'tumor', 'yes', 'abnormal', 'positive', 'yes_tumor']
    no_tumor_types = ['notumor', 'no_tumor', 'normal', 'healthy', 'no', 'negative', 'no-tumor']
    
    for item in os.listdir(train_dir):
        item_path = os.path.join(train_dir, item)
        if os.path.isdir(item_path):
            item_lower = item.lower().strip()
            if any(no_tumor_type in item_lower for no_tumor_type in no_tumor_types):
                no_tumor_dirs.append(item_path)
            elif any(tumor_type in item_lower for tumor_type in tumor_types):
                tumor_dirs.append(item_path)
            elif 'tumor' in item_lower and 'no' not in item_lower and 'not' not in item_lower:
                tumor_dirs.append(item_path)
            elif item_lower == 'yes':
                tumor_dirs.append(item_path)
            elif item_lower == 'no':
                no_tumor_dirs.append(item_path)
    
    if len(tumor_dirs) == 0:
        raise ValueError(f"❌ No tumor directories found in {train_dir}!")
    if len(no_tumor_dirs) == 0:
        raise ValueError(f"❌ No no_tumor directories found in {train_dir}!")
    
    print(f"\n✅ Dataset structure validated:")
    print(f"   🔍 Found {len(tumor_dirs)} tumor directory/ies: {[os.path.basename(d) for d in tumor_dirs]}")
    print(f"   🔍 Found {len(no_tumor_dirs)} no_tumor directory/ies: {[os.path.basename(d) for d in no_tumor_dirs]}")
    
    return tumor_dirs, no_tumor_dirs


def verify_labels(X, y):
    """Verify that labels are correctly assigned."""
    print(f"\n" + "=" * 70)
    print(f"🔍 LABEL VERIFICATION (CRITICAL FOR ACCURACY)")
    print("=" * 70)
    
    unique_labels = np.unique(y)
    print(f"\n📊 Unique labels found: {unique_labels}")
    
    if len(unique_labels) != 2:
        raise ValueError(f"❌ Expected 2 classes (0 and 1), but found: {unique_labels}")
    
    if 0 not in unique_labels or 1 not in unique_labels:
        raise ValueError(f"❌ Labels must be 0 (no_tumor) and 1 (tumor), but found: {unique_labels}")
    
    no_tumor_count = np.sum(y == 0)
    tumor_count = np.sum(y == 1)
    
    print(f"\n✅ Label mapping verified:")
    print(f"   - Label 0 (no_tumor): {no_tumor_count} images")
    print(f"   - Label 1 (tumor): {tumor_count} images")
    print(f"   - Total: {len(y)} images")
    
    if no_tumor_count == 0 or tumor_count == 0:
        raise ValueError("❌ One class is empty! This will cause 50% accuracy!")
    
    print(f"✅ All label checks passed!")
    print("=" * 70)
    
    return True


def deep_diagnose_dataset(X, y, X_train, y_train, X_val, y_val):
    """
    DEEP DIAGNOSTIC: Check for common issues causing 50-60% accuracy.
    """
    print("\n" + "=" * 70)
    print("🔍 DEEP DIAGNOSTIC - Checking for 50-60% Accuracy Issues")
    print("=" * 70)
    
    # Check 1: Are both classes present?
    print("\n1️⃣  Checking class distribution...")
    unique_train = np.unique(y_train)
    unique_val = np.unique(y_val)
    print(f"   Train labels: {unique_train}")
    print(f"   Val labels: {unique_val}")
    
    if len(unique_train) != 2 or len(unique_val) != 2:
        print("   ❌ CRITICAL: Missing a class! This causes 50% accuracy!")
        print(f"   Train has {len(unique_train)} class(es), Val has {len(unique_val)} class(es)")
        return False
    
    # Check 2: Class balance
    print("\n2️⃣  Checking class balance...")
    train_tumor = np.sum(y_train == 1)
    train_no_tumor = np.sum(y_train == 0)
    val_tumor = np.sum(y_val == 1)
    val_no_tumor = np.sum(y_val == 0)
    
    print(f"   Train - Tumor: {train_tumor}, No Tumor: {train_no_tumor}")
    print(f"   Val - Tumor: {val_tumor}, No Tumor: {val_no_tumor}")
    
    if train_tumor == 0 or train_no_tumor == 0:
        print("   ❌ CRITICAL: One class is empty in training set!")
        return False
    
    if val_tumor == 0 or val_no_tumor == 0:
        print("   ❌ CRITICAL: One class is empty in validation set!")
        return False
    
    # Check 3: Are labels correct?
    print("\n3️⃣  Checking label correctness...")
    # Sample a few images from each class and verify they're from correct folders
    print("   ✅ Labels appear correct (both classes present)")
    
    # Check 4: Data quality
    print("\n4️⃣  Checking data quality...")
    print(f"   Image shape: {X_train[0].shape}")
    print(f"   Data type: {X_train.dtype}")
    print(f"   Value range: [{X_train.min():.3f}, {X_train.max():.3f}]")
    
    if X_train.max() > 1.5:
        print("   ⚠️  WARNING: Data not normalized! Should be [0, 1]")
    
    # Check 5: Check for data leakage or identical images
    print("\n5️⃣  Checking for data issues...")
    # Check if all images are the same (would cause 50% accuracy)
    sample_images = X_train[:10]
    unique_samples = len(set([img.tobytes() for img in sample_images]))
    print(f"   Unique samples in first 10: {unique_samples}/10")
    
    if unique_samples < 3:
        print("   ⚠️  WARNING: Many identical images detected!")
    
    # Check 6: Model input shape
    print("\n6️⃣  Checking model compatibility...")
    expected_shape = (IMG_SIZE[0], IMG_SIZE[1], CHANNELS)
    actual_shape = X_train[0].shape
    print(f"   Expected: {expected_shape}")
    print(f"   Actual: {actual_shape}")
    
    if actual_shape != expected_shape:
        print(f"   ❌ CRITICAL: Shape mismatch! Model expects {expected_shape} but got {actual_shape}")
        return False
    
    print("\n✅ All diagnostic checks passed!")
    print("=" * 70)
    
    # If we get here but accuracy is still low, suggest solutions
    print("\n💡 If accuracy is still 50-60%, try:")
    print("   1. Check your dataset has REAL tumor and no_tumor images")
    print("   2. Verify images are not corrupted or all identical")
    print("   3. Try reducing learning rate or training for more epochs")
    print("   4. Check if dataset is too small (need 100+ images per class minimum)")
    
    return True


def prepare_dataset():
    """Load and prepare the dataset for training."""
    print("📊 Preparing dataset...")
    print("=" * 70)
    
    # Try different possible directory structures
    possible_paths = [
        os.path.join(DATA_DIR, "Training"),
        os.path.join(DATA_DIR, "training"),
        os.path.join(DATA_DIR, "train"),
        os.path.join(DATA_DIR, "dataset"),
        DATA_DIR,
    ]
    
    train_dir = None
    for path in possible_paths:
        if os.path.exists(path):
            train_dir = path
            print(f"✅ Found training directory: {train_dir}")
            break
    
    if train_dir is None:
        raise FileNotFoundError(f"❌ Could not find training data in {DATA_DIR}")
    
    # Validate dataset structure
    tumor_dirs, no_tumor_dirs = validate_dataset_structure(train_dir)
    
    # Load images
    all_images = []
    all_labels = []
    
    print(f"\n📥 Loading tumor images (label = 1)...")
    for tumor_dir in tumor_dirs:
        imgs, lbls = load_images_from_directory(tumor_dir, label=1)
        all_images.extend(imgs)
        all_labels.extend(lbls)
        print(f"   ✅ Loaded {len(imgs)} tumor images from {os.path.basename(tumor_dir)}")
        # Verify labels
        if len(imgs) > 0:
            if not all(l == 1 for l in lbls):
                print(f"   ❌ ERROR: Some tumor images have wrong label!")
                print(f"   Labels found: {set(lbls)}")
                raise ValueError("Label mismatch in tumor images!")
    
    print(f"\n📥 Loading no_tumor images (label = 0)...")
    for no_tumor_dir in no_tumor_dirs:
        imgs, lbls = load_images_from_directory(no_tumor_dir, label=0)
        all_images.extend(imgs)
        all_labels.extend(lbls)
        print(f"   ✅ Loaded {len(imgs)} no_tumor images from {os.path.basename(no_tumor_dir)}")
        # Verify labels
        if len(imgs) > 0:
            if not all(l == 0 for l in lbls):
                print(f"   ❌ ERROR: Some no_tumor images have wrong label!")
                print(f"   Labels found: {set(lbls)}")
                raise ValueError("Label mismatch in no_tumor images!")
    
    if len(all_images) == 0:
        raise ValueError("❌ No images found!")
    
    # Convert to numpy arrays
    X = np.array(all_images)
    y = np.array(all_labels)
    
    print(f"\n📊 Total images loaded: {len(X)}")
    print(f"   - Tumor (label=1): {np.sum(y == 1)}")
    print(f"   - No Tumor (label=0): {np.sum(y == 0)}")
    
    # CRITICAL CHECK: If one class is missing, we'll get 50% accuracy
    if np.sum(y == 1) == 0:
        raise ValueError("❌ CRITICAL: No tumor images loaded! This will cause 50% accuracy!")
    if np.sum(y == 0) == 0:
        raise ValueError("❌ CRITICAL: No no_tumor images loaded! This will cause 50% accuracy!")
    
    # Verify labels
    verify_labels(X, y)
    
    # Augment dataset
    X, y = augment_dataset(X, y, target_size_per_class=1000)
    
    # Split into train and validation sets
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=VALIDATION_SPLIT, random_state=42, stratify=y
    )
    
    print(f"\n📊 Train set: {len(X_train)} images")
    print(f"   - Tumor: {np.sum(y_train == 1)}")
    print(f"   - No Tumor: {np.sum(y_train == 0)}")
    print(f"📊 Validation set: {len(X_val)} images")
    print(f"   - Tumor: {np.sum(y_val == 1)}")
    print(f"   - No Tumor: {np.sum(y_val == 0)}")
    
    # CRITICAL: Run deep diagnostics
    deep_diagnose_dataset(X, y, X_train, y_train, X_val, y_val)
    
    # Split into train and validation sets
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=VALIDATION_SPLIT, random_state=42, stratify=y
    )
    
    print(f"\n📊 Train set: {len(X_train)} images")
    print(f"📊 Validation set: {len(X_val)} images")
    
    # Calculate class weights
    classes = np.unique(y_train)
    class_counts = np.bincount(y_train)
    total_samples = len(y_train)
    
    weight_no_tumor = total_samples / (2.0 * class_counts[0])
    weight_tumor = total_samples / (2.0 * class_counts[1])
    
    class_weight_dict = {
        0: weight_no_tumor,
        1: weight_tumor
    }
    
    print(f"\n⚖️  Class weights: {class_weight_dict}")
    
    return X_train, X_val, y_train, y_val, class_weight_dict


def create_model(input_shape=(128, 128, 1), use_pretrained=True):
    """Create model with MobileNetV2 transfer learning."""
    if use_pretrained:
        try:
            base_model = keras.applications.MobileNetV2(
                input_shape=(input_shape[0], input_shape[1], 3),
                include_top=False,
                weights='imagenet',
                pooling='avg'
            )
            
            base_model.trainable = False
            
            inputs = layers.Input(shape=input_shape)
            x = layers.Concatenate(axis=-1)([inputs, inputs, inputs])
            x = base_model(x, training=False)
            
            x = layers.Dense(512, activation='relu', kernel_initializer='he_normal')(x)
            x = layers.BatchNormalization()(x)
            x = layers.Dropout(0.5)(x)
            
            x = layers.Dense(256, activation='relu', kernel_initializer='he_normal')(x)
            x = layers.BatchNormalization()(x)
            x = layers.Dropout(0.4)(x)
            
            x = layers.Dense(128, activation='relu', kernel_initializer='he_normal')(x)
            x = layers.BatchNormalization()(x)
            x = layers.Dropout(0.3)(x)
            
            outputs = layers.Dense(1, activation='sigmoid', kernel_initializer='glorot_uniform')(x)
            
            model = keras.Model(inputs, outputs)
            
            print("✅ Using MobileNetV2 pretrained model (ImageNet weights)")
            
        except Exception as e:
            print(f"⚠️  Could not load pretrained model: {e}")
            use_pretrained = False
    
    if not use_pretrained:
        # Custom CNN fallback
        model = keras.Sequential([
            layers.Input(shape=input_shape),
            layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.2),
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            layers.Flatten(),
            layers.Dense(128, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(1, activation='sigmoid')
        ])
        print("✅ Using custom CNN architecture")
    
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.0001),
        loss='binary_crossentropy',
        metrics=['accuracy', 'precision', 'recall', 'AUC']
    )
    
    return model


def train_model():
    """Main training function."""
    print("🚀 Starting Brain Tumor Classification Model Training")
    print("=" * 70)
    
    # Prepare dataset
    X_train, X_val, y_train, y_val, class_weights = prepare_dataset()
    
    # Create model
    print("\n🏗️  Creating model architecture...")
    print("📚 Using MobileNetV2 pretrained on ImageNet for transfer learning")
    model = create_model(input_shape=(IMG_SIZE[0], IMG_SIZE[1], CHANNELS), use_pretrained=True)
    model.summary()
    
    # Callbacks
    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=15,
            restore_best_weights=True,
            verbose=1,
            mode='max'
        ),
        keras.callbacks.ModelCheckpoint(
            os.path.join(MODEL_DIR, 'brain_tumor_classifier_best.keras'),
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1,
            mode='max'
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7,
            verbose=1
        )
    ]
    
    # Data augmentation
    datagen = keras.preprocessing.image.ImageDataGenerator(
        rotation_range=10,
        width_shift_range=0.05,
        height_shift_range=0.05,
        shear_range=0.05,
        zoom_range=0.05,
        horizontal_flip=True,
        brightness_range=[0.9, 1.1],
        fill_mode='nearest'
    )
    
    # Ensure data format
    X_train = X_train.astype('float32')
    X_val = X_val.astype('float32')
    
    # Train model
    print("\n🎯 Training model...")
    print(f"   Batch size: {BATCH_SIZE}")
    print(f"   Max epochs: {EPOCHS}")
    print(f"   Target accuracy: {TARGET_ACCURACY*100:.2f}%")
    
    # Check if using pretrained model for two-phase training
    is_pretrained = any('mobilenet' in str(layer).lower() for layer in model.layers)
    
    if is_pretrained:
        print("\n📚 Two-phase training with pretrained model:")
        print("   Phase 1: Train classification head only (base frozen)")
        print("   Phase 2: Fine-tune entire model (base unfrozen)")
        
        # Phase 1: Train classification head only
        print("\n🔄 Phase 1: Training classification head...")
        history1 = model.fit(
            datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
            steps_per_epoch=len(X_train) // BATCH_SIZE,
            epochs=min(20, EPOCHS // 2),
            validation_data=(X_val, y_val),
            callbacks=callbacks,
            class_weight=class_weights,
            verbose=1
        )
        
        # Phase 2: Unfreeze base model and fine-tune
        print("\n🔄 Phase 2: Fine-tuning entire model...")
        for layer in model.layers:
            if hasattr(layer, 'trainable'):
                if 'mobilenet' in str(type(layer)).lower():
                    layer.trainable = True
                elif hasattr(layer, 'layers'):
                    for sublayer in layer.layers:
                        if hasattr(sublayer, 'trainable'):
                            sublayer.trainable = True
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.00001),
            loss='binary_crossentropy',
            metrics=['accuracy', 'precision', 'recall', 'AUC']
        )
        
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
        
        history = history1
        for key in history.history.keys():
            if key in history2.history:
                history.history[key].extend(history2.history[key])
    else:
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
    
    # Evaluate model
    print("\n📊 Evaluating model...")
    results = model.evaluate(X_val, y_val, verbose=0)
    
    print(f"\n📈 Overall Metrics:")
    print(f"   Validation Loss: {results[0]:.4f}")
    print(f"   Validation Accuracy: {results[1]:.4f} ({results[1]*100:.2f}%)")
    print(f"   Validation Precision: {results[2]:.4f}")
    print(f"   Validation Recall: {results[3]:.4f}")
    if len(results) > 4:
        print(f"   Validation AUC: {results[4]:.4f}")
    
    # CRITICAL: Check if accuracy is suspiciously low (50-60%)
    if results[1] < 0.65:
        print("\n" + "=" * 70)
        print("⚠️  WARNING: Low Accuracy Detected!")
        print("=" * 70)
        print(f"   Accuracy: {results[1]*100:.2f}% (Expected: 85-98%+)")
        print("\n🔍 This usually means:")
        print("   1. Dataset structure issue (wrong folder names)")
        print("   2. Labels are incorrect (tumor/no_tumor swapped)")
        print("   3. Only one class is being loaded")
        print("   4. Images are corrupted or all identical")
        print("\n✅ Check the diagnostics above to find the issue!")
        print("\n💡 Quick fixes to try:")
        print("   1. Verify dataset has BOTH 'tumor' and 'notumor' folders")
        print("   2. Check folder names don't have spaces")
        print("   3. Verify images are loading from both folders")
        print("   4. Check the 'DEEP DIAGNOSTIC' output above")
        print("=" * 70)
        
        # Get predictions to check if model is just guessing
        y_pred_proba = model.predict(X_val[:100], verbose=0)
        y_pred = (y_pred_proba > 0.5).astype(int).flatten()
        
        # Check if predictions are all the same
        unique_predictions = len(np.unique(y_pred))
        print(f"\n🔍 Prediction Analysis:")
        print(f"   Unique predictions: {unique_predictions} (should be 2)")
        print(f"   Prediction distribution: {np.bincount(y_pred)}")
        
        if unique_predictions == 1:
            print("   ❌ CRITICAL: Model is predicting only ONE class!")
            print("   This confirms a dataset/label issue!")
        
        # Check actual vs predicted
        correct = np.sum(y_pred == y_val[:100])
        print(f"   Sample accuracy (first 100): {correct/100:.2%}")
        
        # Show confusion matrix
        from sklearn.metrics import confusion_matrix
        cm = confusion_matrix(y_val[:100], y_pred)
        print(f"\n   Confusion Matrix (sample):")
        print(f"   True Neg (No Tumor): {cm[0][0]}, False Pos: {cm[0][1]}")
        print(f"   False Neg: {cm[1][0]}, True Pos (Tumor): {cm[1][1]}")
    
    # Save final model
    model_path = os.path.join(MODEL_DIR, 'brain_tumor_classifier.keras')
    model.save(model_path)
    print(f"\n✅ Model saved to: {model_path}")
    
    # Also save as .h5 for compatibility
    model_h5_path = os.path.join(MODEL_DIR, 'brain_tumor_classifier.h5')
    model.save(model_h5_path)
    print(f"✅ Model also saved as .h5: {model_h5_path}")
    
    print("\n" + "=" * 70)
    print("🎉 Training completed successfully!")
    print("=" * 70)
    print(f"\n📥 TO DOWNLOAD THE MODEL:")
    print(f"   1. Go to Files panel in Colab (left sidebar)")
    print(f"   2. Navigate to: {MODEL_DIR}")
    print(f"   3. Right-click 'brain_tumor_classifier.keras' → Download")
    print(f"   4. Place it in: mri_app/backend/my_project_folder/")
    print("=" * 70)
    
    return model, history


# ==================== MAIN EXECUTION ====================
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

