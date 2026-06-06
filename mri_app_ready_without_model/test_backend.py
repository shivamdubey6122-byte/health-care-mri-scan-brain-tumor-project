#!/usr/bin/env python3
"""
Quick test script to verify backend is running and accessible
"""
import requests
import sys

def test_backend():
    url = "http://127.0.0.1:8000/"
    
    print("=" * 60)
    print("Testing Backend Connection")
    print("=" * 60)
    print(f"Testing URL: {url}")
    print()
    
    try:
        print("1. Testing root endpoint...")
        response = requests.get(url, timeout=5)
        print(f"   ✅ Status: {response.status_code}")
        print(f"   ✅ Response: {response.json()}")
        print()
        
        print("2. Testing /predict endpoint (should fail without file)...")
        response = requests.post(f"{url}predict", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 422:
            print("   ✅ Endpoint exists (422 is expected without file)")
        else:
            print(f"   Response: {response.text[:200]}")
        print()
        
        print("=" * 60)
        print("✅ Backend is running and accessible!")
        print("=" * 60)
        return True
        
    except requests.exceptions.ConnectionError:
        print("=" * 60)
        print("❌ ERROR: Cannot connect to backend!")
        print("=" * 60)
        print()
        print("The backend server is not running or not accessible.")
        print()
        print("To start the backend:")
        print("  1. Open a terminal")
        print("  2. Run: cd mri_app_ready_without_model\\mri_app\\backend")
        print("  3. Run: python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000")
        print()
        return False
        
    except Exception as e:
        print("=" * 60)
        print(f"❌ ERROR: {e}")
        print("=" * 60)
        return False

if __name__ == "__main__":
    success = test_backend()
    sys.exit(0 if success else 1)

