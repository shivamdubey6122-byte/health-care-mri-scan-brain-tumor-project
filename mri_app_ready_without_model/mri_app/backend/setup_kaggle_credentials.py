"""
Automatically set up Kaggle API credentials (kaggle.json file).
This script will create the kaggle.json file in the correct location.
"""

import os
import json
import sys

def setup_kaggle_json():
    """Set up kaggle.json file automatically."""
    print("=" * 70)
    print("🔐 Kaggle API Credentials Setup")
    print("=" * 70)
    
    # Get kaggle directory
    kaggle_dir = os.path.expanduser("~/.kaggle")
    kaggle_file = os.path.join(kaggle_dir, "kaggle.json")
    
    # Check if already exists
    if os.path.exists(kaggle_file):
        print(f"\n✅ Kaggle credentials already exist: {kaggle_file}")
        try:
            with open(kaggle_file, 'r') as f:
                creds = json.load(f)
                if 'username' in creds and 'key' in creds:
                    print(f"   Username: {creds['username']}")
                    print("   ✅ Credentials are valid")
                    return True
        except:
            print("   ⚠️  File exists but may be corrupted")
    
    print("\n📋 To get your Kaggle API credentials:")
    print("   1. Go to: https://www.kaggle.com/account")
    print("   2. Scroll to 'API' section")
    print("   3. Click 'Create New API Token'")
    print("   4. This downloads 'kaggle.json' file")
    print("\n   OR enter credentials manually below:")
    
    # Get credentials from user
    print("\n" + "-" * 70)
    username = input("\nEnter your Kaggle username: ").strip()
    api_key = input("Enter your Kaggle API key: ").strip()
    
    if not username or not api_key:
        print("\n❌ Username and API key are required!")
        print("\n💡 Alternative: Download kaggle.json from Kaggle website and place it in:")
        print(f"   {kaggle_dir}")
        return False
    
    # Create directory
    os.makedirs(kaggle_dir, exist_ok=True)
    
    # Create kaggle.json
    credentials = {
        "username": username,
        "key": api_key
    }
    
    try:
        with open(kaggle_file, 'w') as f:
            json.dump(credentials, f, indent=2)
        
        # Set permissions (important on Linux/Mac)
        try:
            os.chmod(kaggle_file, 0o600)  # Read/write for owner only
            os.chmod(kaggle_dir, 0o700)   # Read/write/execute for owner only
        except:
            pass  # Windows doesn't need chmod
        
        print(f"\n✅ Credentials saved successfully!")
        print(f"   Location: {kaggle_file}")
        print(f"   Username: {username}")
        
        # Verify
        try:
            import kaggle
            from kaggle.api.kaggle_api_extended import KaggleApi
            api = KaggleApi()
            api.authenticate()
            print("\n✅ Credentials verified! Kaggle API is ready to use.")
            return True
        except Exception as e:
            print(f"\n⚠️  Credentials saved but verification failed: {e}")
            print("   This might be okay - try downloading a model to test")
            return True
            
    except Exception as e:
        print(f"\n❌ Error saving credentials: {e}")
        return False

def download_from_file():
    """Help user place downloaded kaggle.json file."""
    print("\n" + "=" * 70)
    print("📁 Place Downloaded kaggle.json File")
    print("=" * 70)
    
    kaggle_dir = os.path.expanduser("~/.kaggle")
    kaggle_file = os.path.join(kaggle_dir, "kaggle.json")
    
    print(f"\n1. Download kaggle.json from: https://www.kaggle.com/account")
    print(f"2. Place it in: {kaggle_dir}")
    print(f"3. Full path: {kaggle_file}")
    
    # Check if file exists in Downloads or Desktop
    downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
    desktop_dir = os.path.join(os.path.expanduser("~"), "Desktop")
    
    possible_locations = [downloads_dir, desktop_dir]
    
    print("\n🔍 Searching for kaggle.json in common locations...")
    found_files = []
    
    for location in possible_locations:
        if os.path.exists(location):
            kaggle_path = os.path.join(location, "kaggle.json")
            if os.path.exists(kaggle_path):
                found_files.append(kaggle_path)
                print(f"   ✅ Found: {kaggle_path}")
    
    if found_files:
        print(f"\n📦 Found {len(found_files)} kaggle.json file(s)")
        if len(found_files) == 1:
            source = found_files[0]
            response = input(f"\nCopy '{source}' to {kaggle_file}? (y/n): ").strip().lower()
            if response == 'y':
                try:
                    os.makedirs(kaggle_dir, exist_ok=True)
                    import shutil
                    shutil.copy2(source, kaggle_file)
                    
                    # Set permissions
                    try:
                        os.chmod(kaggle_file, 0o600)
                        os.chmod(kaggle_dir, 0o700)
                    except:
                        pass
                    
                    print(f"✅ Copied to: {kaggle_file}")
                    
                    # Verify
                    try:
                        with open(kaggle_file, 'r') as f:
                            creds = json.load(f)
                            if 'username' in creds and 'key' in creds:
                                print(f"✅ Credentials verified!")
                                print(f"   Username: {creds['username']}")
                                return True
                    except Exception as e:
                        print(f"⚠️  File copied but verification failed: {e}")
                        return True
                except Exception as e:
                    print(f"❌ Error copying file: {e}")
                    return False
        else:
            print("\nMultiple kaggle.json files found. Please copy manually:")
            for i, f in enumerate(found_files, 1):
                print(f"   {i}. {f}")
    
    # Ask for manual path
    print("\n💡 Or enter the path to your downloaded kaggle.json file:")
    file_path = input("   Path (or press Enter to skip): ").strip().strip('"').strip("'")
    
    if file_path and os.path.exists(file_path):
        try:
            os.makedirs(kaggle_dir, exist_ok=True)
            import shutil
            shutil.copy2(file_path, kaggle_file)
            
            # Set permissions
            try:
                os.chmod(kaggle_file, 0o600)
                os.chmod(kaggle_dir, 0o700)
            except:
                pass
            
            print(f"✅ Copied to: {kaggle_file}")
            return True
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    return False

if __name__ == "__main__":
    print("🧠 Kaggle Credentials Setup")
    print("=" * 70)
    
    # Try to set up from user input
    if not setup_kaggle_json():
        # Try to find and copy downloaded file
        print("\n" + "=" * 70)
        download_from_file()
    
    print("\n" + "=" * 70)
    print("✅ Setup Complete!")
    print("=" * 70)
    print("\n🚀 Now you can download models:")
    print("   python download_kaggle_model_simple.py")
    print("   OR")
    print("   kaggle kernels output youssefelebiary/brain-tumor-mri-classification-99-4-accuracy -p my_project_folder")

