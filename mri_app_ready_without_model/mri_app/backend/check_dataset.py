"""Quick script to check which dataset will be used for training."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "brain_tumor_data")

yes_dir = os.path.join(DATA_DIR, "yes")
no_dir = os.path.join(DATA_DIR, "no")
train_dir = os.path.join(DATA_DIR, "Training")

print("=" * 70)
print("📊 CURRENT DATASET CONFIGURATION")
print("=" * 70)
print(f"\nDATA_DIR: {DATA_DIR}")
print(f"Exists: {os.path.exists(DATA_DIR)}")

print("\n" + "-" * 70)
print("Dataset Structure Check:")
print("-" * 70)

if os.path.exists(yes_dir) and os.path.exists(no_dir):
    yes_count = len([f for f in os.listdir(yes_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
    no_count = len([f for f in os.listdir(no_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
    print(f"✅ OLD DATASET FOUND (yes/no folders)")
    print(f"   yes/ folder: {yes_count} images (tumor)")
    print(f"   no/ folder: {no_count} images (no_tumor)")
    print(f"\n🎯 WILL USE: OLD DATASET (yes/no folders)")
elif os.path.exists(train_dir):
    print(f"✅ NEW DATASET FOUND (Training/ folder)")
    print(f"   Training/ folder exists")
    print(f"\n🎯 WILL USE: NEW DATASET (Training/ folder)")
else:
    print("❌ NO DATASET FOUND")
    print("   Please add your dataset to:", DATA_DIR)

print("\n" + "=" * 70)

