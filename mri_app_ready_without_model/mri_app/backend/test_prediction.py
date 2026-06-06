"""
Quick test script to test the prediction API
"""
import requests
import os

# Test with a sample image from the dataset
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "brain_tumor_data")

# Try to find a test image
test_images = [
    os.path.join(DATA_DIR, "Training", "pituitary", "Tr-pi_0001.jpg"),  # Tumor
    os.path.join(DATA_DIR, "Training", "notumor", "Tr-no_0001.jpg"),    # No tumor
    os.path.join(DATA_DIR, "Testing", "pituitary", "Te-pi_0001.jpg"),   # Tumor test
    os.path.join(DATA_DIR, "Testing", "notumor", "Te-no_0001.jpg"),     # No tumor test
]

test_image = None
for img_path in test_images:
    if os.path.exists(img_path):
        test_image = img_path
        break

if not test_image:
    # Find any image
    for root, dirs, files in os.walk(os.path.join(DATA_DIR, "Training")):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                test_image = os.path.join(root, file)
                break
        if test_image:
            break

if not test_image:
    print("❌ No test image found!")
    exit(1)

print(f"🧪 Testing prediction with: {test_image}")
print(f"   Image type: {'Tumor' if 'notumor' not in test_image.lower() else 'No Tumor'}")

# Make prediction request
url = "http://localhost:8000/predict"

try:
    with open(test_image, 'rb') as f:
        files = {'file': (os.path.basename(test_image), f, 'image/jpeg')}
        response = requests.post(url, files=files)
    
    if response.status_code == 200:
        result = response.json()
        print("\n✅ Prediction successful!")
        print(f"   Label: {result['prediction']['label']}")
        print(f"   Confidence: {result['prediction']['confidence']:.2%}")
        if 'prob_tumor' in result['prediction']:
            print(f"   Probability (Tumor): {result['prediction']['prob_tumor']:.2%}")
            print(f"   Probability (No Tumor): {result['prediction']['prob_no_tumor']:.2%}")
    else:
        print(f"\n❌ Error: {response.status_code}")
        print(f"   {response.text}")
except Exception as e:
    print(f"\n❌ Error making request: {e}")

