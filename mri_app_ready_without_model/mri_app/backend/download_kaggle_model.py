"""
Download the best brain tumor detection model from Kaggle.
This script searches for and downloads high-accuracy pretrained models from Kaggle.
"""

import os
import sys
import subprocess
import json
import shutil
from pathlib import Path

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "my_project_folder")

# Best Kaggle models for brain tumor detection (99%+ accuracy)
KAGGLE_MODELS = [
    {
        "name": "Youssef Elebiary - 99.4% Accuracy",
        "notebook": "youssefelebiary/brain-tumor-mri-classification-99-4-accuracy",
        "description": "Achieved 99.4% accuracy on brain tumor MRI classification",
        "output_file": "brain_tumor_kaggle_best.keras"
    },
    {
        "name": "Brain Tumor Classification - High Accuracy",
        "notebook": "sartajbhuvaji/brain-tumor-classification-using-cnn",
        "description": "CNN-based brain tumor classification with high accuracy",
        "output_file": "brain_tumor_kaggle_cnn.keras"
    }
]

def install_kaggle():
    """Install Kaggle package if not available."""
    try:
        import kaggle
        return True
    except ImportError:
        print("📦 Installing Kaggle package...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "kaggle", "--quiet"])
            import kaggle
            return True
        except Exception as e:
            print(f"❌ Failed to install Kaggle: {e}")
            return False

def check_kaggle_credentials():
    """Check if Kaggle API credentials are set up."""
    kaggle_dir = os.path.expanduser("~/.kaggle")
    kaggle_file = os.path.join(kaggle_dir, "kaggle.json")
    
    if os.path.exists(kaggle_file):
        try:
            with open(kaggle_file, 'r') as f:
                creds = json.load(f)
                if 'username' in creds and 'key' in creds:
                    return True
        except:
            pass
    
    return False

def setup_kaggle_credentials():
    """Guide user to set up Kaggle credentials."""
    print("\n" + "=" * 70)
    print("🔐 Kaggle API Credentials Required")
    print("=" * 70)
    print("\nTo download models from Kaggle, you need API credentials:")
    print("\n1. Go to: https://www.kaggle.com/account")
    print("2. Scroll down to 'API' section")
    print("3. Click 'Create New API Token'")
    print("4. This downloads 'kaggle.json' file")
    print("5. Place it in: ~/.kaggle/kaggle.json")
    print("   (On Windows: C:\\Users\\YourUsername\\.kaggle\\kaggle.json)")
    print("\nOr enter credentials manually:")
    
    username = input("\nEnter Kaggle username: ").strip()
    key = input("Enter Kaggle API key: ").strip()
    
    if username and key:
        kaggle_dir = os.path.expanduser("~/.kaggle")
        os.makedirs(kaggle_dir, exist_ok=True)
        kaggle_file = os.path.join(kaggle_dir, "kaggle.json")
        
        creds = {"username": username, "key": key}
        with open(kaggle_file, 'w') as f:
            json.dump(creds, f)
        
        # Set permissions (important on Linux/Mac)
        os.chmod(kaggle_file, 0o600)
        os.chmod(kaggle_dir, 0o700)
        
        print(f"✅ Credentials saved to: {kaggle_file}")
        return True
    
    return False

def download_kaggle_notebook_output(notebook_path, output_dir):
    """Download output files from a Kaggle notebook using CLI command."""
    try:
        import kaggle
        from kaggle.api.kaggle_api_extended import KaggleApi
        
        api = KaggleApi()
        api.authenticate()
        
        # Extract username and notebook slug
        parts = notebook_path.split('/')
        if len(parts) != 2:
            print(f"❌ Invalid notebook path format: {notebook_path}")
            return False
        
        username, notebook_slug = parts
        
        print(f"📥 Downloading from notebook: {notebook_path}")
        
        # Use CLI command format: kaggle kernels output username/notebook-slug -p /path/to/dest
        try:
            # Method 1: Try using API with path parameter
            api.kernels_output(username, notebook_slug, path=output_dir)
            print(f"✅ Downloaded outputs to: {output_dir}")
            return True
        except Exception as api_error:
            # Method 2: Use subprocess to run CLI command directly
            print(f"   Trying CLI command method...")
            try:
                cmd = [
                    sys.executable, "-m", "kaggle",
                    "kernels", "output",
                    notebook_path,
                    "-p", output_dir
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, check=True)
                print(f"✅ Downloaded outputs to: {output_dir}")
                return True
            except subprocess.CalledProcessError as cli_error:
                print(f"⚠️  CLI command failed: {cli_error.stderr}")
                # Method 3: Try without path parameter (downloads to current dir)
                try:
                    api.kernels_output(username, notebook_slug)
                    # Move files to target directory
                    import glob
                    current_dir = os.getcwd()
                    output_files = glob.glob(f"{notebook_slug}*", root_dir=current_dir)
                    if not output_files:
                        # Try in current directory
                        output_files = [f for f in os.listdir(current_dir) if notebook_slug in f]
                    
                    if output_files:
                        for f in output_files:
                            src = os.path.join(current_dir, f)
                            if os.path.isfile(src):
                                dst = os.path.join(output_dir, os.path.basename(f))
                                shutil.move(src, dst)
                        print(f"✅ Downloaded outputs to: {output_dir}")
                        return True
                except Exception as e3:
                    print(f"⚠️  Could not download outputs: {e3}")
                    print("   The notebook may not have published outputs.")
                    return False
            
    except Exception as e:
        print(f"❌ Error downloading from Kaggle: {e}")
        return False

def find_model_files(directory):
    """Find model files (.keras, .h5) in directory."""
    model_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(('.keras', '.h5', '.pb', '.savedmodel')):
                # Skip small files (likely not models)
                filepath = os.path.join(root, file)
                if os.path.getsize(filepath) > 1000000:  # > 1MB
                    model_files.append(filepath)
    return model_files

def download_best_kaggle_model():
    """Download the best brain tumor model from Kaggle."""
    print("=" * 70)
    print("🧠 Downloading Best Brain Tumor Model from Kaggle")
    print("=" * 70)
    
    # Install Kaggle
    if not install_kaggle():
        print("\n❌ Could not install Kaggle package")
        return None
    
    # Check credentials
    if not check_kaggle_credentials():
        print("\n⚠️  Kaggle credentials not found")
        if not setup_kaggle_credentials():
            print("\n❌ Could not set up Kaggle credentials")
            print("\n📋 Manual Download Instructions:")
            print("=" * 70)
            print("\n1. Visit: https://www.kaggle.com/code/youssefelebiary/brain-tumor-mri-classification-99-4-accuracy")
            print("2. Click 'Output' tab")
            print("3. Download the model file (.keras or .h5)")
            print("4. Place it in: my_project_folder/")
            print("5. Rename it to: brain_tumor_kaggle_best.keras")
            return None
    
    os.makedirs(MODEL_DIR, exist_ok=True)
    temp_dir = os.path.join(BASE_DIR, "temp_kaggle_download")
    
    # Try downloading from best model
    best_model = KAGGLE_MODELS[0]
    print(f"\n🎯 Downloading: {best_model['name']}")
    print(f"   Notebook: {best_model['notebook']}")
    print(f"   Description: {best_model['description']}")
    
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir, exist_ok=True)
    
    # Download notebook outputs
    if download_kaggle_notebook_output(best_model['notebook'], temp_dir):
        # Find model files
        model_files = find_model_files(temp_dir)
        
        if model_files:
            print(f"\n✅ Found {len(model_files)} model file(s):")
            for mf in model_files:
                print(f"   - {os.path.basename(mf)} ({os.path.getsize(mf) / 1024 / 1024:.2f} MB)")
            
            # Copy the largest model file (likely the best one)
            largest_model = max(model_files, key=os.path.getsize)
            target_path = os.path.join(MODEL_DIR, best_model['output_file'])
            
            print(f"\n📦 Copying model to: {target_path}")
            shutil.copy2(largest_model, target_path)
            
            # Cleanup
            shutil.rmtree(temp_dir)
            
            print(f"\n✅ Successfully downloaded model!")
            print(f"   Location: {target_path}")
            print(f"   Size: {os.path.getsize(target_path) / 1024 / 1024:.2f} MB")
            
            return target_path
        else:
            print("\n⚠️  No model files found in notebook outputs")
            print("   The notebook may need to be run first to generate outputs")
    
    # Cleanup
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    
    return None

def download_from_kaggle_datasets():
    """Try downloading from Kaggle datasets that contain models."""
    print("\n🔄 Trying alternative: Kaggle Datasets...")
    
    # Popular brain tumor datasets (these are datasets, not model repositories)
    # Most datasets don't contain models, they contain data
    # We'll skip this and provide manual instructions instead
    print("   ⚠️  Most Kaggle datasets contain data, not trained models.")
    print("   💡 Better to download model from notebook outputs manually.")
    return None

def main():
    """Main function."""
    print("🧠 Best Kaggle Brain Tumor Model Downloader")
    print("=" * 70)
    
    # Try downloading from notebook
    model_path = download_best_kaggle_model()
    
    # If that fails, try datasets
    if not model_path:
        model_path = download_from_kaggle_datasets()
    
    if model_path:
        print("\n" + "=" * 70)
        print("✅ Model Download Complete!")
        print("=" * 70)
        print(f"\n📦 Model saved to: {model_path}")
        print("\n🚀 Next Steps:")
        print("1. The backend will automatically use this model")
        print("2. Start backend: python -m uvicorn app:app --reload --port 8000")
        print("3. Test with frontend!")
    else:
        print("\n" + "=" * 70)
        print("📋 Manual Download Required")
        print("=" * 70)
        print("\nCould not automatically download model. Please download manually:")
        print("\n1. Visit: https://www.kaggle.com/code/youssefelebiary/brain-tumor-mri-classification-99-4-accuracy")
        print("2. Click 'Output' tab")
        print("3. Download the model file (.keras or .h5)")
        print("4. Place in: my_project_folder/")
        print("5. Rename to: brain_tumor_kaggle_best.keras")
        print("\nOr use any other high-accuracy brain tumor model from Kaggle!")

if __name__ == "__main__":
    main()

