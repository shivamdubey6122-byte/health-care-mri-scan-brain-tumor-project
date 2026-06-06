"""
Quick test to verify model loading works before starting the backend.
"""

import os
import sys

# Add current directory to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# Import the model loading logic
MODEL_DIR = os.path.join(BASE_DIR, "my_project_folder")

print("=" * 70)
print("🧪 Testing Backend Model Loading")
print("=" * 70)

# Check if model file exists
model_path = os.path.join(MODEL_DIR, "brainTumor.keras")
if not os.path.exists(model_path):
    print(f"❌ Model file not found: {model_path}")
    sys.exit(1)

print(f"✅ Model file exists: {model_path}")

# Try loading
try:
    import tensorflow as tf
    print(f"✅ TensorFlow version: {tf.__version__}")
    
    print(f"\n🔄 Loading model...")
    model = tf.keras.models.load_model(model_path, compile=False, safe_mode=False)
    print(f"✅ Model loaded successfully!")
    
    print(f"   Input shape: {model.input_shape}")
    print(f"   Output shape: {model.output_shape}")
    
    # Test warmup
    if model.input_shape and len(model.input_shape) >= 4:
        h, w, c = int(model.input_shape[1]), int(model.input_shape[2]), int(model.input_shape[3])
        dummy = tf.zeros((1, h, w, c), dtype=tf.float32)
        _ = model.predict(dummy, verbose=0)
        print(f"✅ Warmup successful!")
    
    print("\n" + "=" * 70)
    print("✅ ALL TESTS PASSED - Model is ready!")
    print("=" * 70)
    print("\n💡 You can now start the backend:")
    print("   python -m uvicorn app:app --reload --port 8000")
    
except Exception as e:
    print(f"\n❌ Model loading failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

