"""
Automated script to download brain tumor dataset from Kaggle.
This script handles the entire download and extraction process.
"""

import os
import sys
import zipfile
import subprocess
import shutil
from pathlib import Path

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "brain_tumor_data")
# Original dataset
DATASET_NAME = "masoudnickparvar/brain-tumor-mri-dataset"


def install_kaggle():
    """Install kaggle package if not available."""
    try:
        import kaggle
        return True
    except ImportError:
        print("📦 Installing kaggle package...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "kaggle", "--quiet"])
            import kaggle
            print("✅ Kaggle package installed successfully!")
            return True
        except Exception as e:
            print(f"❌ Failed to install kaggle: {e}")
            return False


def check_kaggle_credentials():
    """Check if Kaggle API credentials are set up."""
    import kaggle
    
    # Check for kaggle.json in common locations
    home = os.path.expanduser("~")
    kaggle_dirs = [
        os.path.join(home, ".kaggle"),
        os.path.join(home, "kaggle"),
    ]
    
    for kaggle_dir in kaggle_dirs:
        kaggle_json = os.path.join(kaggle_dir, "kaggle.json")
        if os.path.exists(kaggle_json):
            # Set environment variable if not set
            if "KAGGLE_CONFIG_DIR" not in os.environ:
                os.environ["KAGGLE_CONFIG_DIR"] = kaggle_dir
            return True
    
    return False


def setup_kaggle_credentials():
    """Guide user to set up Kaggle credentials."""
    print("\n" + "=" * 70)
    print("⚠️  Kaggle API Credentials Required")
    print("=" * 70)
    print("\nTo download the dataset, you need to set up Kaggle API credentials:")
    print("\n1. Go to: https://www.kaggle.com/settings")
    print("2. Scroll down to 'API' section")
    print("3. Click 'Create New API Token'")
    print("4. This will download a file called 'kaggle.json'")
    print("\n5. Place the kaggle.json file in one of these locations:")
    
    home = os.path.expanduser("~")
    if sys.platform == "win32":
        kaggle_path = os.path.join(home, ".kaggle")
        print(f"   Windows: {kaggle_path}\\kaggle.json")
        print(f"   Or create folder: {kaggle_path}")
    else:
        kaggle_path = os.path.join(home, ".kaggle")
        print(f"   Linux/Mac: {kaggle_path}/kaggle.json")
    
    print("\n6. Set proper permissions (Linux/Mac only):")
    print(f"   chmod 600 {kaggle_path}/kaggle.json")
    print("\n7. Run this script again after setting up credentials.")
    print("=" * 70)
    return False


def download_kaggle_dataset():
    """Download dataset from Kaggle using the API."""
    print("\n🚀 Starting Kaggle Dataset Download")
    print("=" * 70)
    
    # Install kaggle if needed
    if not install_kaggle():
        return False
    
    # Check credentials
    if not check_kaggle_credentials():
        return setup_kaggle_credentials()
    
    try:
        import kaggle
        
        # Create data directory
        os.makedirs(DATA_DIR, exist_ok=True)
        
        # Change to data directory for download
        original_dir = os.getcwd()
        os.chdir(BASE_DIR)
        
        print(f"\n📥 Downloading dataset: {DATASET_NAME}")
        print("   This may take several minutes depending on your internet speed...")
        
        # Download dataset
        kaggle.api.dataset_download_files(
            DATASET_NAME,
            path=DATA_DIR,
            unzip=True,
            quiet=False
        )
        
        os.chdir(original_dir)
        
        print(f"\n✅ Dataset downloaded successfully to: {DATA_DIR}")
        return True
        
    except Exception as e:
        print(f"\n❌ Error downloading dataset: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure you have accepted the dataset terms on Kaggle")
        print("2. Verify your kaggle.json credentials are correct")
        print("3. Check your internet connection")
        return False


def check_dataset_structure():
    """Check if dataset exists and has correct structure."""
    if not os.path.exists(DATA_DIR):
        print(f"❌ Dataset directory not found: {DATA_DIR}")
        return False
    
    # Look for image files
    image_count = 0
    tumor_count = 0
    no_tumor_count = 0
    
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
    
    for root, dirs, files in os.walk(DATA_DIR):
        for file in files:
            if any(file.lower().endswith(ext) for ext in valid_extensions):
                image_count += 1
                path_lower = root.lower()
                if 'tumor' in path_lower and 'no' not in path_lower:
                    tumor_count += 1
                elif 'no' in path_lower or 'normal' in path_lower:
                    no_tumor_count += 1
    
    print(f"\n📊 Dataset Check Results:")
    print(f"   Total images found: {image_count}")
    print(f"   Tumor images: {tumor_count}")
    print(f"   No tumor images: {no_tumor_count}")
    
    if image_count == 0:
        print("\n❌ No images found in dataset directory!")
        return False
    elif tumor_count == 0 or no_tumor_count == 0:
        print("\n⚠️  Warning: Missing one of the classes (tumor or no_tumor)")
        print("   The training script will try to auto-detect class folders")
        return True
    else:
        print("\n✅ Dataset structure looks good!")
        return True


if __name__ == "__main__":
    print("=" * 70)
    print("🧠 Brain Tumor MRI Dataset Downloader")
    print("=" * 70)
    
    # Check if dataset already exists
    if os.path.exists(DATA_DIR) and check_dataset_structure():
        print("\n✅ Dataset already exists and looks good!")
        response = input("\nDo you want to re-download? (y/n): ").strip().lower()
        if response != 'y':
            print("Keeping existing dataset.")
            sys.exit(0)
        else:
            print("Removing existing dataset...")
            shutil.rmtree(DATA_DIR)
    
    # Download dataset
    if download_kaggle_dataset():
        print("\n" + "=" * 70)
        print("📊 Verifying downloaded dataset...")
        print("=" * 70)
        if check_dataset_structure():
            print("\n🎉 Dataset is ready for training!")
            print(f"\nNext step: Run 'python train_brain_tumor_model.py' to train your model.")
        else:
            print("\n⚠️  Dataset downloaded but structure may need adjustment.")
            print("   The training script will try to auto-detect the structure.")
    else:
        print("\n" + "=" * 70)
        print("📋 Manual Download Instructions")
        print("=" * 70)
        print("\nIf automatic download failed, you can manually download:")
        print(f"1. Visit: https://www.kaggle.com/datasets/{DATASET_NAME}")
        print("2. Click 'Download' (requires Kaggle account)")
        print("3. Extract the zip file to:", DATA_DIR)
        print("\nExpected structure:")
        print("  brain_tumor_data/")
        print("  ├── Training/")
        print("  │   ├── tumor/")
        print("  │   └── no_tumor/")
        print("  └── Testing/")

