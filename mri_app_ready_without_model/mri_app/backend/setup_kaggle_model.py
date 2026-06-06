"""
Simple script to help set up Kaggle model manually.
This guides you through the process and verifies the setup.
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "my_project_folder")
TARGET_MODEL = "brain_tumor_kaggle_best.keras"

def check_model_exists():
    """Check if the Kaggle model exists."""
    model_path = os.path.join(MODEL_DIR, TARGET_MODEL)
    if os.path.exists(model_path):
        size_mb = os.path.getsize(model_path) / (1024 * 1024)
        print(f"✅ Model found: {TARGET_MODEL}")
        print(f"   Location: {model_path}")
        print(f"   Size: {size_mb:.2f} MB")
        return True
    return False

def check_other_models():
    """Check for other model files that could be used."""
    if not os.path.exists(MODEL_DIR):
        return []
    
    models = []
    for file in os.listdir(MODEL_DIR):
        if file.endswith(('.keras', '.h5')) and 'brain' in file.lower() and 'diabetes' not in file.lower():
            filepath = os.path.join(MODEL_DIR, file)
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            models.append((file, size_mb))
    
    return models

def main():
    """Main setup function."""
    print("=" * 70)
    print("🧠 Kaggle Brain Tumor Model Setup")
    print("=" * 70)
    
    # Check if model exists
    if check_model_exists():
        print("\n✅ Setup complete! Model is ready to use.")
        print("\n🚀 Start backend:")
        print("   python -m uvicorn app:app --reload --port 8000")
        return
    
    print(f"\n❌ Model not found: {TARGET_MODEL}")
    print(f"   Expected location: {MODEL_DIR}/{TARGET_MODEL}")
    
    # Check for other models
    other_models = check_other_models()
    if other_models:
        print(f"\n📦 Found {len(other_models)} other model(s):")
        for name, size in other_models:
            print(f"   - {name} ({size:.2f} MB)")
        
        print("\n💡 Options:")
        print("   1. Rename one of these to 'brain_tumor_kaggle_best.keras'")
        print("   2. Or download the best model from Kaggle (see instructions below)")
    
    # Instructions
    print("\n" + "=" * 70)
    print("📥 Download Instructions")
    print("=" * 70)
    print("\n1. Visit: https://www.kaggle.com/code/youssefelebiary/brain-tumor-mri-classification-99-4-accuracy")
    print("2. Click 'Output' tab")
    print("3. Download the model file (.keras or .h5)")
    print("4. Place in: my_project_folder/")
    print("5. Rename to: brain_tumor_kaggle_best.keras")
    print("\nOr see: MANUAL_KAGGLE_MODEL_DOWNLOAD.md for detailed instructions")
    
    # Offer to rename existing model
    if other_models:
        print("\n" + "=" * 70)
        response = input(f"\nWould you like to rename '{other_models[0][0]}' to '{TARGET_MODEL}'? (y/n): ").strip().lower()
        if response == 'y':
            old_path = os.path.join(MODEL_DIR, other_models[0][0])
            new_path = os.path.join(MODEL_DIR, TARGET_MODEL)
            try:
                os.rename(old_path, new_path)
                print(f"✅ Renamed to: {TARGET_MODEL}")
                print("\n🚀 Start backend:")
                print("   python -m uvicorn app:app --reload --port 8000")
            except Exception as e:
                print(f"❌ Error renaming: {e}")

if __name__ == "__main__":
    main()

