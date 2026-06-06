"""
Test script to diagnose model loading issues.
Run this to see exactly what's wrong with model loading.
"""

import os
import sys
import traceback

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "my_project_folder")

print("=" * 70)
print("🔍 Model Loading Diagnostic Test")
print("=" * 70)

# Check TensorFlow
print("\n1️⃣ Checking TensorFlow...")
try:
    import tensorflow as tf
    print(f"   ✅ TensorFlow version: {tf.__version__}")
except Exception as e:
    print(f"   ❌ TensorFlow not installed: {e}")
    print("   Install: pip install tensorflow")
    sys.exit(1)

# List available models
print("\n2️⃣ Checking available models...")
models = []
if os.path.exists(MODEL_DIR):
    for file in os.listdir(MODEL_DIR):
        if file.endswith(('.keras', '.h5')) and 'brain' in file.lower() and 'diabetes' not in file.lower():
            filepath = os.path.join(MODEL_DIR, file)
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            models.append((file, filepath, size_mb))
            print(f"   - {file} ({size_mb:.2f} MB)")

if not models:
    print("   ❌ No model files found!")
    sys.exit(1)

# Try loading each model
print("\n3️⃣ Testing model loading...")
for model_name, model_path, size_mb in models:
    print(f"\n   Testing: {model_name}")
    
    loading_methods = [
        ("compile=False, safe_mode=False", {"compile": False, "safe_mode": False}),
        ("compile=False, safe_mode=True", {"compile": False, "safe_mode": True}),
        ("compile=True", {"compile": True, "safe_mode": False}),
    ]
    
    loaded = False
    for method_name, kwargs in loading_methods:
        try:
            print(f"      Trying: {method_name}...", end=" ")
            model = tf.keras.models.load_model(model_path, **kwargs)
            print("✅ SUCCESS!")
            loaded = True
            
            # Check model info
            print(f"      Model input shape: {model.input_shape}")
            print(f"      Model output shape: {model.output_shape}")
            print(f"      Model summary:")
            model.summary(print_fn=lambda x: print(f"         {x}") if "Model:" in x or "Total params" in x else None)
            
            break
        except Exception as e:
            error_msg = str(e)
            print(f"❌ FAILED")
            print(f"         Error: {error_msg[:200]}")
            if "Lambda" in error_msg:
                print(f"         ⚠️  Lambda layer issue detected")
            if "shape" in error_msg.lower():
                print(f"         ⚠️  Shape mismatch issue")
    
    if loaded:
        print(f"\n   ✅ {model_name} CAN BE LOADED!")
        print(f"   💡 Use this model in the backend")
        break
    else:
        print(f"   ❌ {model_name} FAILED TO LOAD")

print("\n" + "=" * 70)
print("✅ Diagnostic complete!")
print("=" * 70)

