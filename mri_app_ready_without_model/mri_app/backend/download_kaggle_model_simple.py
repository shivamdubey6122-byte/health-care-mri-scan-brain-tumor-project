"""
Simple script to download Kaggle model using CLI command.
Uses the exact command format: kaggle kernels output username/notebook -p /path
"""

import os
import subprocess
import sys
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "my_project_folder")
NOTEBOOK_PATH = "youssefelebiary/brain-tumor-mri-classification-99-4-accuracy"
TARGET_MODEL = "brain_tumor_kaggle_best.keras"

def check_kaggle_installed():
    """Check if Kaggle CLI is installed."""
    try:
        result = subprocess.run(["kaggle", "--version"], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False

def download_model():
    """Download model using Kaggle CLI command."""
    print("=" * 70)
    print("🧠 Downloading Best Kaggle Brain Tumor Model")
    print("=" * 70)
    
    # Check if Kaggle is installed
    if not check_kaggle_installed():
        print("\n❌ Kaggle CLI not found!")
        print("\n📦 Install it:")
        print("   pip install kaggle")
        print("\n🔐 Then set up credentials:")
        print("   1. Go to: https://www.kaggle.com/account")
        print("   2. Click 'Create New API Token'")
        print("   3. Place kaggle.json in: C:\\Users\\shiva\\.kaggle\\")
        return False
    
    # Create model directory
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    print(f"\n📥 Downloading from: {NOTEBOOK_PATH}")
    print(f"📁 Destination: {MODEL_DIR}")
    
    # Run Kaggle CLI command
    cmd = [
        "kaggle",
        "kernels",
        "output",
        NOTEBOOK_PATH,
        "-p", MODEL_DIR
    ]
    
    print(f"\n🔄 Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(result.stdout)
        print("✅ Download completed!")
        
        # Find downloaded model files
        model_files = []
        for file in os.listdir(MODEL_DIR):
            if file.endswith(('.keras', '.h5', '.pb')) and 'diabetes' not in file.lower():
                filepath = os.path.join(MODEL_DIR, file)
                if os.path.getsize(filepath) > 1000000:  # > 1MB
                    model_files.append((file, os.path.getsize(filepath)))
        
        if model_files:
            print(f"\n📦 Found {len(model_files)} model file(s):")
            for name, size in model_files:
                print(f"   - {name} ({size / 1024 / 1024:.2f} MB)")
            
            # Rename the largest one to target name
            largest = max(model_files, key=lambda x: x[1])
            if largest[0] != TARGET_MODEL:
                old_path = os.path.join(MODEL_DIR, largest[0])
                new_path = os.path.join(MODEL_DIR, TARGET_MODEL)
                
                # If target already exists, remove it
                if os.path.exists(new_path):
                    os.remove(new_path)
                
                shutil.move(old_path, new_path)
                print(f"\n✅ Renamed to: {TARGET_MODEL}")
            
            print(f"\n✅ Model ready: {os.path.join(MODEL_DIR, TARGET_MODEL)}")
            return True
        else:
            print("\n⚠️  No model files found in download")
            print("   The notebook may not have published outputs")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Download failed!")
        print(f"   Error: {e.stderr}")
        print("\n💡 Troubleshooting:")
        print("   1. Check Kaggle credentials are set up")
        print("   2. Verify notebook has published outputs")
        print("   3. Try manual download (see MANUAL_KAGGLE_MODEL_DOWNLOAD.md)")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = download_model()
    
    if success:
        print("\n" + "=" * 70)
        print("✅ Setup Complete!")
        print("=" * 70)
        print("\n🚀 Start backend:")
        print("   python -m uvicorn app:app --reload --port 8000")
        print("\nThe backend will automatically use: brain_tumor_kaggle_best.keras")
    else:
        print("\n" + "=" * 70)
        print("📋 Manual Download Required")
        print("=" * 70)
        print("\nSee: MANUAL_KAGGLE_MODEL_DOWNLOAD.md for instructions")

