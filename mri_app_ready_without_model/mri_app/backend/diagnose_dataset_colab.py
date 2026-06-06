"""
Quick Dataset Diagnostic Script for Google Colab
Run this BEFORE training to check if your dataset is correct.

This will identify issues that cause 50-60% accuracy.
"""

import os
import numpy as np
from PIL import Image

# ==================== CONFIGURATION ====================
DATA_DIR = "/content/brain_tumor_data"  # Change if your dataset is elsewhere

print("=" * 70)
print("🔍 DATASET DIAGNOSTIC TOOL")
print("=" * 70)
print("This will check your dataset for common issues causing 50-60% accuracy")
print("=" * 70)

# Step 1: Check if dataset exists
print("\n1️⃣  Checking dataset location...")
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
        print(f"   ✅ Found: {train_dir}")
        break

if train_dir is None:
    print(f"   ❌ Dataset not found in {DATA_DIR}")
    print(f"   Please check your dataset path!")
    exit(1)

# Step 2: List all folders
print("\n2️⃣  Checking folder structure...")
all_folders = [d for d in os.listdir(train_dir) if os.path.isdir(os.path.join(train_dir, d))]
print(f"   Found {len(all_folders)} folders:")
for folder in all_folders:
    folder_path = os.path.join(train_dir, folder)
    # Count images
    image_count = 0
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
    for f in os.listdir(folder_path):
        if any(f.lower().endswith(ext) for ext in valid_extensions):
            image_count += 1
    print(f"      - {folder}/ ({image_count} images)")

# Step 3: Identify tumor and no_tumor folders
print("\n3️⃣  Identifying class folders...")
tumor_folders = []
no_tumor_folders = []

tumor_keywords = ['tumor', 'yes', 'glioma', 'meningioma', 'pituitary', 'abnormal', 'positive']
no_tumor_keywords = ['notumor', 'no_tumor', 'no', 'normal', 'healthy', 'negative']

for folder in all_folders:
    folder_lower = folder.lower()
    # Check no_tumor first (to avoid matching "notumor" as tumor)
    if any(keyword in folder_lower for keyword in no_tumor_keywords):
        no_tumor_folders.append(folder)
    elif any(keyword in folder_lower for keyword in tumor_keywords):
        tumor_folders.append(folder)
    elif 'tumor' in folder_lower and 'no' not in folder_lower and 'not' not in folder_lower:
        tumor_folders.append(folder)

print(f"   Tumor folders: {tumor_folders}")
print(f"   No Tumor folders: {no_tumor_folders}")

# Step 4: Check if both classes found
print("\n4️⃣  Checking for both classes...")
if len(tumor_folders) == 0:
    print("   ❌ CRITICAL: No tumor folders found!")
    print("   This will cause 50% accuracy!")
    print("   Expected folder names: tumor, yes, glioma, meningioma, pituitary")
    exit(1)

if len(no_tumor_folders) == 0:
    print("   ❌ CRITICAL: No no_tumor folders found!")
    print("   This will cause 50% accuracy!")
    print("   Expected folder names: notumor, no_tumor, no, normal, healthy")
    exit(1)

print("   ✅ Both classes found!")

# Step 5: Count images in each class
print("\n5️⃣  Counting images per class...")
total_tumor = 0
total_no_tumor = 0

valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}

for folder in tumor_folders:
    folder_path = os.path.join(train_dir, folder)
    count = len([f for f in os.listdir(folder_path) 
                if any(f.lower().endswith(ext) for ext in valid_extensions)])
    total_tumor += count
    print(f"   {folder}: {count} images")

for folder in no_tumor_folders:
    folder_path = os.path.join(train_dir, folder)
    count = len([f for f in os.listdir(folder_path) 
                if any(f.lower().endswith(ext) for ext in valid_extensions)])
    total_no_tumor += count
    print(f"   {folder}: {count} images")

print(f"\n   Total Tumor: {total_tumor}")
print(f"   Total No Tumor: {total_no_tumor}")

if total_tumor == 0:
    print("   ❌ CRITICAL: Zero tumor images! This will cause 50% accuracy!")
    exit(1)

if total_no_tumor == 0:
    print("   ❌ CRITICAL: Zero no_tumor images! This will cause 50% accuracy!")
    exit(1)

# Step 6: Check for problematic folder names
print("\n6️⃣  Checking folder names...")
problematic = []
for folder in all_folders:
    if ' ' in folder or '-' in folder:
        problematic.append(folder)

if problematic:
    print(f"   ⚠️  Found folders with spaces/hyphens:")
    for p in problematic:
        print(f"      - '{p}'")
    print(f"   💡 Recommended: Rename to 'tumor' and 'notumor' (no spaces)")
else:
    print("   ✅ Folder names look good")

# Step 7: Sample image check
print("\n7️⃣  Checking sample images...")
sample_tumor_path = os.path.join(train_dir, tumor_folders[0])
sample_no_tumor_path = os.path.join(train_dir, no_tumor_folders[0])

tumor_files = [f for f in os.listdir(sample_tumor_path) 
               if any(f.lower().endswith(ext) for ext in valid_extensions)]
no_tumor_files = [f for f in os.listdir(sample_no_tumor_path) 
                  if any(f.lower().endswith(ext) for ext in valid_extensions)]

if len(tumor_files) > 0:
    try:
        img = Image.open(os.path.join(sample_tumor_path, tumor_files[0]))
        print(f"   ✅ Tumor image loads: {img.size}, mode: {img.mode}")
    except Exception as e:
        print(f"   ❌ Error loading tumor image: {e}")

if len(no_tumor_files) > 0:
    try:
        img = Image.open(os.path.join(sample_no_tumor_path, no_tumor_files[0]))
        print(f"   ✅ No_tumor image loads: {img.size}, mode: {img.mode}")
    except Exception as e:
        print(f"   ❌ Error loading no_tumor image: {e}")

# Final Summary
print("\n" + "=" * 70)
print("📊 DIAGNOSTIC SUMMARY")
print("=" * 70)
print(f"Dataset location: {train_dir}")
print(f"Tumor images: {total_tumor}")
print(f"No Tumor images: {total_no_tumor}")
print(f"Total images: {total_tumor + total_no_tumor}")

if total_tumor > 0 and total_no_tumor > 0:
    ratio = total_tumor / total_no_tumor
    print(f"Class ratio: {ratio:.2f}:1 (tumor:no_tumor)")
    
    if ratio < 0.1 or ratio > 10:
        print("   ⚠️  WARNING: Severe class imbalance!")
    else:
        print("   ✅ Classes are reasonably balanced")

print("\n✅ Dataset structure looks OK!")
print("   If accuracy is still 50-60%, check:")
print("   1. Are images actually different? (not all identical)")
print("   2. Are labels correct? (tumor images in tumor folder)")
print("   3. Try training with more epochs")
print("=" * 70)

