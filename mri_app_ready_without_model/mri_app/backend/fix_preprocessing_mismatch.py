"""
Diagnostic script to identify preprocessing differences between training and inference.
This will help fix the 99% vs 59% accuracy issue.
"""

import numpy as np
from PIL import Image
from skimage.transform import resize
import os

# Simulate training preprocessing
def training_preprocess(image_path, img_size=(128, 128)):
    """How images are preprocessed during training"""
    img = Image.open(image_path)
    img = img.convert('L')  # Direct to grayscale
    img = img.resize(img_size, Image.LANCZOS)  # PIL resize
    img_array = np.array(img, dtype=np.float32) / 255.0  # Normalize
    img_array = np.expand_dims(img_array, axis=-1)  # Add channel
    return img_array

# Simulate inference preprocessing
def inference_preprocess(image_path, img_size=(128, 128)):
    """How images are preprocessed during inference"""
    img = Image.open(image_path)
    img = img.convert('RGB')  # Convert to RGB first
    img_array = np.array(img, dtype=np.float32)
    
    # Convert to grayscale (average RGB channels)
    if img_array.ndim == 3 and img_array.shape[-1] == 3:
        img_array = img_array.mean(axis=-1, keepdims=True)
    elif img_array.ndim == 2:
        img_array = img_array[..., np.newaxis]
    
    # Use skimage resize
    img_array = resize(
        img_array,
        (img_size[0], img_size[1], 1),
        preserve_range=True,
        anti_aliasing=True,
    ).astype(np.float32)
    
    img_array = img_array / 255.0  # Normalize
    return np.expand_dims(img_array, axis=0)

# Compare preprocessing
def compare_preprocessing(image_path):
    """Compare training vs inference preprocessing"""
    train_preprocessed = training_preprocess(image_path)
    infer_preprocessed = inference_preprocess(image_path)
    
    print(f"\n📊 Preprocessing Comparison for: {os.path.basename(image_path)}")
    print(f"   Training shape: {train_preprocessed.shape}")
    print(f"   Inference shape: {infer_preprocessed.shape}")
    print(f"   Training range: [{train_preprocessed.min():.4f}, {train_preprocessed.max():.4f}]")
    print(f"   Inference range: [{infer_preprocessed.min():.4f}, {infer_preprocessed.max():.4f}]")
    
    # Compare pixel values
    if train_preprocessed.shape == infer_preprocessed.shape:
        diff = np.abs(train_preprocessed - infer_preprocessed)
        print(f"   Max difference: {diff.max():.4f}")
        print(f"   Mean difference: {diff.mean():.4f}")
        if diff.max() > 0.1:
            print(f"   ⚠️  WARNING: Large difference detected! This will cause accuracy drop!")
        else:
            print(f"   ✅ Differences are small")
    else:
        print(f"   ❌ CRITICAL: Shape mismatch!")

if __name__ == "__main__":
    # Test with a sample image
    data_dir = "brain_tumor_data/Training"
    
    # Find a test image
    test_image = None
    for root, dirs, files in os.walk(data_dir):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                test_image = os.path.join(root, file)
                break
        if test_image:
            break
    
    if test_image:
        compare_preprocessing(test_image)
    else:
        print("❌ No test image found")

