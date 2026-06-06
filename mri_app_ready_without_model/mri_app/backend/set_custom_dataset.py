"""
Helper script to easily set a custom dataset path for training.
Run this before training to configure your dataset.
"""

import os

# Get the training script path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRAIN_SCRIPT = os.path.join(BASE_DIR, "train_brain_tumor_model.py")

print("=" * 70)
print("📁 Custom Dataset Configuration")
print("=" * 70)
print("\nThis script will help you set a custom dataset path for training.")
print("\nYour dataset should have one of these structures:")
print("  Option 1: yes/ and no/ folders")
print("  Option 2: Training/ folder with tumor/ and notumor/ subfolders")
print("  Option 3: Direct tumor/ and notumor/ folders")
print()

# Get dataset path from user
dataset_path = input("Enter your dataset folder path (or press Enter to use default): ").strip()

if not dataset_path:
    print("\n✅ Using default dataset: brain_tumor_data/")
    print("   To use a custom dataset, edit DATA_DIR in train_brain_tumor_model.py")
    exit(0)

# Validate path
if not os.path.exists(dataset_path):
    print(f"\n❌ Error: Path does not exist: {dataset_path}")
    print("   Please check the path and try again.")
    exit(1)

# Check if it looks like a valid dataset
has_images = False
for root, dirs, files in os.walk(dataset_path):
    for file in files:
        if file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tiff')):
            has_images = True
            break
    if has_images:
        break

if not has_images:
    print(f"\n⚠️  Warning: No images found in {dataset_path}")
    print("   Make sure your dataset contains image files (.jpg, .png, etc.)")
    response = input("   Continue anyway? (y/n): ").strip().lower()
    if response != 'y':
        exit(1)

# Read the training script
with open(TRAIN_SCRIPT, 'r', encoding='utf-8') as f:
    content = f.read()

# Convert path to Python format (handle Windows paths)
if os.path.sep == '\\':
    # Windows path - use raw string
    python_path = repr(dataset_path)
else:
    # Unix path
    python_path = repr(dataset_path)

# Find and replace DATA_DIR
lines = content.split('\n')
new_lines = []
in_config = False
replaced = False

for i, line in enumerate(lines):
    if 'DATA_DIR = os.path.join(BASE_DIR, "brain_tumor_data")' in line:
        # Replace with custom path
        new_lines.append(f'DATA_DIR = {python_path}  # Custom dataset path')
        replaced = True
        print(f"\n✅ Updated line {i+1}:")
        print(f"   Old: {line.strip()}")
        print(f"   New: DATA_DIR = {python_path}")
    elif 'DATA_DIR = r"' in line or 'DATA_DIR = "' in line:
        # Already has a custom path, replace it
        new_lines.append(f'DATA_DIR = {python_path}  # Custom dataset path')
        replaced = True
        print(f"\n✅ Updated line {i+1}:")
        print(f"   Old: {line.strip()}")
        print(f"   New: DATA_DIR = {python_path}")
    else:
        new_lines.append(line)

if not replaced:
    print("\n⚠️  Could not find DATA_DIR in training script.")
    print("   Please manually edit train_brain_tumor_model.py and set:")
    print(f"   DATA_DIR = {python_path}")
    exit(1)

# Write back
with open(TRAIN_SCRIPT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(new_lines))

print("\n" + "=" * 70)
print("✅ Dataset path configured successfully!")
print("=" * 70)
print(f"\n📁 Dataset path: {dataset_path}")
print("\n🚀 Next step: Run training")
print("   python train_brain_tumor_model.py")
print("\n" + "=" * 70)

