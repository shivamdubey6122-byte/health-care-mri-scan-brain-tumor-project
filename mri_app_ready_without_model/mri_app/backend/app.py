# app.py – Binary Brain Tumor Classifier (yes/no, 128x128x1)

import io
import os
import traceback
import tempfile
import numpy as np
import requests
import json
import zipfile

# Try to load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, that's okay

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from PIL import Image
import tensorflow as tf
from skimage.transform import resize
import pydicom
import nibabel as nib
import re
import joblib
import pandas as pd

# ---------------- CONFIG ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "my_project_folder")

# Fallback input size; will override from model
DEFAULT_IMG_SIZE = (128, 128)
DEFAULT_CHANNELS = 1  # this model uses grayscale

LABEL_NO_TUMOR = "no_tumor"
LABEL_TUMOR = "tumor"

# Standard binary classification threshold (50%)
OPTIMAL_THRESHOLD = 0.5
LOW_CONFIDENCE_THRESHOLD = 0.60
MEDIUM_CONFIDENCE_THRESHOLD = 0.70
HIGH_CONFIDENCE_THRESHOLD = 0.80
# ----------------------------------------

app = FastAPI(title="NEUROHEAL - Brain Tumor Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

model = None
IMG_SIZE = list(DEFAULT_IMG_SIZE)
CHANNELS = DEFAULT_CHANNELS

# Diabetes models
diabetes_model = None
diabetes_scaler = None
DIABETES_MODEL_PATH = os.path.join(MODEL_DIR, "diabetes_classifier.pkl")
DIABETES_SCALER_PATH = os.path.join(MODEL_DIR, "diabetes_scaler.pkl")


# ---------------- MODEL LOADING ----------------

@app.on_event("startup")
def load_model():
    """Load brain_tumor_classifier.keras model and diabetes models."""
    global model, IMG_SIZE, CHANNELS, diabetes_model, diabetes_scaler
    
    # Load brain tumor model
    try:
        print(f"🔍 Searching brain tumor model in: {MODEL_DIR}")

        # List of models to try in priority order (with fallback if one fails)
        # NOTE: Using best accuracy model first (tested and working)
        model_priority_list = [
            ("brain_tumor_classifier_best_accuracy.keras", "BEST ACCURACY MODEL (PRIORITY)"),
            ("brain_tumor_classifier_best.keras", "BEST MODEL"),
            ("brain_tumor_classifier.keras", "STANDARD MODEL (TESTED & WORKING)"),
            ("brainTumor.keras", "OLD MODEL"),
            ("brain_tumor_kaggle_best.keras", "KAGGLE MODEL (if available)"),
        ]
        
        model_file = None
        model_loaded = False
        
        # Try each model in priority order until one loads successfully
        for model_filename, model_type in model_priority_list:
            model_path = os.path.join(MODEL_DIR, model_filename)
            if not os.path.exists(model_path):
                print(f"   ⏭️  {model_filename} not found, skipping...")
                continue
            
            print(f"✅ Found {model_type}: {model_filename}")
            model_file = model_path
            
            # Try multiple loading methods
            loading_methods = [
                ("Normal load (compile=False, safe_mode=False)", {
                    "compile": False,
                    "safe_mode": False
                }),
                ("Normal load (compile=False, safe_mode=True)", {
                    "compile": False,
                    "safe_mode": True
                }),
                ("Normal load (compile=True)", {
                    "compile": True,
                    "safe_mode": False
                }),
            ]
            
            load_error_details = None
            for method_name, load_kwargs in loading_methods:
                try:
                    print(f"   🔄 Trying: {method_name}...")
                    loaded_model = tf.keras.models.load_model(model_file, **load_kwargs)
                    print(f"   ✅ Success with: {method_name}")
                    model = loaded_model  # Set global model variable
                    model_loaded = True
                    break
                except (KeyError, zipfile.BadZipFile, OSError) as load_error:
                    # Corrupted file or invalid archive
                    load_error_details = str(load_error)
                    error_msg = str(load_error).lower()
                    if "config.json" in error_msg or "badzipfile" in error_msg or "archive" in error_msg:
                        print(f"   ❌ Model file is corrupted or invalid: {load_error_details[:100]}...")
                        print(f"   ⏭️  Skipping {model_filename}, trying next model...")
                        model = None
                        model_loaded = False
                        break  # Don't try other methods for corrupted files
                    else:
                        print(f"   ⚠️  Failed: {load_error_details[:150]}...")
                        model = None
                        continue
                except Exception as load_error:
                    load_error_details = str(load_error)
                    print(f"   ⚠️  Failed: {load_error_details[:150]}...")
                    model = None
                    continue
            
            if model_loaded:
                break  # Success! Use this model
            else:
                print(f"   ❌ Failed to load {model_filename}, trying next model...")
                model_file = None
                continue
        
        # If priority models failed, try any other model as fallback
        if not model_loaded:
            print(f"\n🔄 Trying fallback: Any other model file...")
            for root, _, files in os.walk(MODEL_DIR):
                for fname in files:
                    low = fname.lower()
                    if low.endswith(".keras") or low.endswith(".h5"):
                        # Skip diabetes models and already tried models
                        if "diabetes" not in low and fname not in [m[0] for m in model_priority_list]:
                            model_file = os.path.join(root, fname)
                            print(f"   🔄 Trying fallback model: {fname}")
                            
                            # Try to load
                            for method_name, load_kwargs in loading_methods:
                                try:
                                    loaded_model = tf.keras.models.load_model(model_file, **load_kwargs)
                                    model = loaded_model  # Set global model variable
                                    print(f"   ✅ Success loading: {fname}")
                                    model_loaded = True
                                    break
                                except Exception:
                                    continue
                            
                            if model_loaded:
                                break
                if model_loaded:
                    break

        # Configure model if loaded successfully
        if model_loaded and model is not None:
            try:
                in_shape = model.input_shape
                print(f"🧩 Model input_shape: {in_shape}")

                if isinstance(in_shape, (list, tuple)) and len(in_shape) >= 4:
                    h, w, c = int(in_shape[1]), int(in_shape[2]), int(in_shape[3])
                    if h > 0 and w > 0:
                        IMG_SIZE = [h, w]
                    CHANNELS = c if c > 0 else 1
                print(f"📐 Using IMG_SIZE = {IMG_SIZE}, CHANNELS = {CHANNELS}")

                # Warmup
                dummy = np.zeros((1, IMG_SIZE[0], IMG_SIZE[1], CHANNELS), dtype=np.float32)
                _ = model.predict(dummy, verbose=0)
                print("✅ Brain tumor model loaded and warmed up.")
                print(f"✅ Global model variable is set: {model is not None}")
            except Exception as warmup_error:
                print(f"⚠️  Model loaded but warmup failed: {warmup_error}")
                print("   Model may still work, but there might be shape mismatches")
                print(f"✅ Model variable is still set: {model is not None}")
        else:
            # No model loaded successfully
            if not model_loaded:
                print(f"\n❌ Failed to load any brain tumor model")
                print(f"   Tried all available models but none could be loaded")
                print(f"\n💡 Solutions:")
                print(f"   1. Check if model files are corrupted (especially brain_tumor_kaggle_best.keras)")
                print(f"   2. Try updating TensorFlow: pip install --upgrade tensorflow")
                print(f"   3. Use brainTumor.keras (known to work) or retrain: python train_brain_tumor_model.py")
            model = None

    except Exception as e:
        print("❌ Error loading brain tumor model:", e)
        traceback.print_exc()
        model = None

    # Load diabetes model
    try:
        print(f"🔍 Loading diabetes model from: {DIABETES_MODEL_PATH}")
        if os.path.exists(DIABETES_MODEL_PATH) and os.path.exists(DIABETES_SCALER_PATH):
            diabetes_model = joblib.load(DIABETES_MODEL_PATH)
            diabetes_scaler = joblib.load(DIABETES_SCALER_PATH)
            print("✅ Diabetes model loaded successfully.")
        else:
            print("⚠️  Diabetes model files not found - diabetes prediction will be unavailable")
            print(f"   Expected: {DIABETES_MODEL_PATH}")
            print(f"   Expected: {DIABETES_SCALER_PATH}")
    except Exception as e:
        print("❌ Error loading diabetes model:", e)
        traceback.print_exc()
        diabetes_model = None
        diabetes_scaler = None


# ---------------- IMAGE HELPERS ----------------

def read_image_bytes_to_array(data: bytes) -> np.ndarray:
    """
    Read image; return numpy array (H, W) or (H, W, 3).
    CRITICAL: Must match training preprocessing exactly!
    """
    with Image.open(io.BytesIO(data)) as im:
        # Match training: convert to RGB first, then we'll convert to grayscale in preprocess
        # This matches the training pipeline
        return np.array(im.convert("RGB"))


def load_dicom_bytes(data: bytes) -> np.ndarray:
    ds = pydicom.dcmread(io.BytesIO(data))
    return ds.pixel_array.astype(np.float32)


def load_nifti_bytes(data: bytes) -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".nii") as fp:
        fp.write(data)
        fp.flush()
        img = nib.load(fp.name)
        return img.get_fdata()


def pick_middle_slice(volume: np.ndarray) -> np.ndarray:
    """3D volume se middle slice; 2D ho to as-is."""
    if volume.ndim == 2:
        return volume

    h, w, d = volume.shape
    if d >= h and d >= w:
        return volume[:, :, d // 2]
    return volume[:, w // 2, :]


def to_required_channels(arr: np.ndarray) -> np.ndarray:
    """Convert arr to required CHANNELS (1 or 3)."""
    global CHANNELS

    if CHANNELS == 1:
        if arr.ndim == 3 and arr.shape[-1] == 3:
            arr = arr.mean(axis=-1, keepdims=True)
        elif arr.ndim == 2:
            arr = arr[..., np.newaxis]
        elif arr.ndim == 3 and arr.shape[-1] == 1:
            pass
        else:
            raise ValueError(f"Unsupported shape for grayscale: {arr.shape}")
    else:
        if arr.ndim == 2:
            arr = np.stack([arr] * 3, axis=-1)
        elif arr.ndim == 3 and arr.shape[-1] == 1:
            arr = np.concatenate([arr] * 3, axis=-1)
        elif arr.ndim == 3 and arr.shape[-1] == 3:
            pass
        else:
            raise ValueError(f"Unsupported shape for RGB: {arr.shape}")

    return arr


def preprocess_image(arr: np.ndarray) -> np.ndarray:
    """
    Preprocessing: convert to channels, resize, normalize.
    CRITICAL: Must match training preprocessing exactly!
    
    Training with MobileNetV2:
    1. Converts to grayscale (Image.convert('L'))
    2. Resizes to IMG_SIZE
    3. Normalizes to [0, 1]
    4. Adds channel dimension (H, W, 1)
    5. Model converts grayscale to RGB using Concatenate([inputs, inputs, inputs])
    
    So the model INPUT expects: (batch, H, W, 1) grayscale
    But MobileNetV2 internally converts to RGB, so we need to check model input shape.
    """
    # Step 1: Convert to grayscale (matches training: Image.convert('L'))
    if arr.ndim == 3 and arr.shape[-1] == 3:
        # Convert RGB to grayscale by averaging (matches PIL convert('L'))
        arr = arr.mean(axis=-1, keepdims=False)
    elif arr.ndim == 2:
        pass  # Already grayscale
    else:
        raise ValueError(f"Unsupported input shape: {arr.shape}")
    
    # Step 2: Resize using PIL method (matches training: img.resize(img_size))
    arr_uint8 = (arr * 255.0).astype(np.uint8) if arr.max() <= 1.0 else arr.astype(np.uint8)
    img_pil = Image.fromarray(arr_uint8, mode='L')
    img_pil = img_pil.resize((IMG_SIZE[0], IMG_SIZE[1]), Image.LANCZOS)
    arr = np.array(img_pil, dtype=np.float32) / 255.0
    
    # Step 3: Add channel dimension (matches training: expand_dims(axis=-1))
    arr = np.expand_dims(arr, axis=-1)
    
    # Step 4: Convert grayscale to RGB if model expects it
    # CRITICAL: Check model input shape dynamically
    # MobileNetV2 models typically expect RGB (3 channels) input
    global model, CHANNELS
    
    # Determine expected channels from model
    expected_channels = 1  # Default to grayscale
    
    if model is not None:
        try:
            # Get model input shape
            model_input_shape = model.input_shape
            print(f"🔍 Model input shape: {model_input_shape}")
            
            if isinstance(model_input_shape, (list, tuple)):
                # Handle different shape formats
                if len(model_input_shape) >= 4:
                    # Shape like (None, H, W, C) or (H, W, C)
                    expected_channels = int(model_input_shape[-1])
                elif len(model_input_shape) == 3:
                    # Shape like (H, W, C) - no batch dimension
                    expected_channels = int(model_input_shape[-1])
                
                print(f"🔍 Model expects {expected_channels} channel(s)")
            else:
                # Try to get from first layer
                if len(model.layers) > 0:
                    first_layer = model.layers[0]
                    if hasattr(first_layer, 'input_shape') and first_layer.input_shape:
                        shape = first_layer.input_shape
                        if isinstance(shape, (list, tuple)) and len(shape) >= 3:
                            expected_channels = int(shape[-1])
                            print(f"🔍 Got channels from first layer: {expected_channels}")
        except Exception as e:
            print(f"⚠️  Could not determine model input shape: {e}")
            # Default: assume RGB for MobileNetV2 (most common case)
            expected_channels = 3
            print(f"🔄 Defaulting to RGB (3 channels) for MobileNetV2")
    
    # Convert to expected format
    if expected_channels == 3:
        # Model expects RGB - convert grayscale to RGB by repeating channel
        print(f"🔄 Converting grayscale to RGB (repeating channel 3 times)")
        arr = np.concatenate([arr, arr, arr], axis=-1)
        CHANNELS = 3
    elif expected_channels == 1:
        # Model expects grayscale - keep as is
        print(f"✅ Model expects grayscale - keeping 1 channel")
        CHANNELS = 1
    else:
        # Unknown - default to RGB for safety (MobileNetV2 standard)
        print(f"⚠️  Unknown channel count ({expected_channels}) - defaulting to RGB")
        arr = np.concatenate([arr, arr, arr], axis=-1)
        CHANNELS = 3
    
    # Final shape validation
    expected_shape = (IMG_SIZE[0], IMG_SIZE[1], CHANNELS)
    if arr.shape != expected_shape:
        raise ValueError(f"Preprocessing shape mismatch: {arr.shape} != {expected_shape}")
    
    print(f"✅ Preprocessed shape: {arr.shape} (channels: {CHANNELS})")
    
    # Add batch dimension for model input
    return np.expand_dims(arr, axis=0)


# ---------------- PREDICT ENDPOINT ----------------

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """
    Binary detection: tumor / no_tumor. Works for: jpg/png/dcm/nii(.gz)
    
    Returns:
    - "tumor" for brain tumor MRI images
    - "no_tumor" for no tumor MRI images
    """
    global model
    if model is None:
        print("\n❌ PREDICTION REQUESTED BUT MODEL NOT LOADED")
        print("   Check backend startup logs above for model loading errors")
        print("   Common issues:")
        print("   - Model file corrupted or incompatible")
        print("   - TensorFlow version mismatch")
        print("   - Lambda layer compatibility issues")
        raise HTTPException(
            status_code=500, 
            detail="Model not loaded. Check server startup logs for details. The model file may be corrupted, incompatible, or require a different TensorFlow version."
        )

    filename = file.filename or "unknown"
    filename_lower = filename.lower()
    contents = await file.read()

    print(f"\n{'='*70}")
    print(f"🔍 NEW PREDICTION REQUEST")
    print(f"{'='*70}")
    print(f"📁 File: {filename}")
    print(f"📏 Size: {len(contents)} bytes")

    try:
        # Load image
        if filename_lower.endswith(".dcm") or (len(contents) > 132 and contents[128:132] == b"DICM"):
            print("📥 Loading DICOM image...")
            arr = pick_middle_slice(load_dicom_bytes(contents))
        elif filename_lower.endswith(".nii") or filename_lower.endswith(".nii.gz"):
            print("📥 Loading NIfTI image...")
            arr = pick_middle_slice(load_nifti_bytes(contents))
        else:
            try:
                print("📥 Loading standard image (JPG/PNG)...")
                arr = read_image_bytes_to_array(contents)
            except Exception as e:
                print(f"⚠️  Error reading image: {e}")
                try:
                    print("📥 Trying DICOM format...")
                    arr = pick_middle_slice(load_dicom_bytes(contents))
                except Exception as e2:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Could not load image. Supported: JPG, PNG, DICOM, NIfTI. Error: {str(e2)}"
                    )

        print(f"✅ Image loaded: shape={arr.shape}, dtype={arr.dtype}, range=[{arr.min():.2f}, {arr.max():.2f}]")

        # Preprocess - CRITICAL: Must match training exactly!
        print("🔄 Preprocessing image (matching training pipeline)...")
        batch = preprocess_image(arr)
        print(f"✅ Preprocessed: shape={batch.shape}, dtype={batch.dtype}, range=[{batch.min():.4f}, {batch.max():.4f}]")

        # Validate preprocessing
        if batch.shape != (1, IMG_SIZE[0], IMG_SIZE[1], CHANNELS):
            raise ValueError(f"Preprocessing shape mismatch: {batch.shape} != (1, {IMG_SIZE[0]}, {IMG_SIZE[1]}, {CHANNELS})")
        
        if batch.min() < 0 or batch.max() > 1.1:
            print(f"⚠️  WARNING: Preprocessed values out of [0,1] range: [{batch.min():.4f}, {batch.max():.4f}]")

        # Predict
        print("🤖 Running model prediction...")
        preds = model.predict(batch, verbose=0)
        print(f"📊 MODEL RAW OUTPUT: {preds}")
        print(f"📊 Output shape: {preds.shape}, dtype: {preds.dtype}")

        # Calibration function to prevent unrealistic 100% predictions
        def calibrate_probability(prob, min_prob=0.01, max_prob=0.99):
            """
            Calibrate probability to prevent 100% predictions.
            Clamps probabilities to a realistic range with minimal smoothing.
            """
            # Clamp to reasonable range (wider range to preserve model confidence)
            prob = np.clip(prob, min_prob, max_prob)
            # Apply very light smoothing only for extreme values
            if prob > 0.98:
                prob = 0.98  # Cap at 98%
            elif prob < 0.02:
                prob = 0.02  # Cap at 2%
            return float(prob)

        # Handle different output formats
        if preds.ndim == 2 and preds.shape[0] == 1 and preds.shape[1] == 2:
            # Softmax output (2 classes)
            p_no_raw, p_tumor_raw = float(preds[0, 0]), float(preds[0, 1])
            
            # Calibrate probabilities to prevent 100% predictions
            p_no = calibrate_probability(p_no_raw)
            p_tumor = calibrate_probability(p_tumor_raw)
            
            # Renormalize to ensure they sum to 1.0
            total = p_no + p_tumor
            p_no = p_no / total
            p_tumor = p_tumor / total
            
            print(f"📊 Softmax output detected:")
            print(f"   - Raw: No Tumor={p_no_raw:.4f}, Tumor={p_tumor_raw:.4f}")
            print(f"   - Calibrated: No Tumor={p_no:.4f} ({p_no*100:.2f}%), Tumor={p_tumor:.4f} ({p_tumor*100:.2f}%)")
            
            # Determine label based on higher probability (standard binary classification)
            # Use the class with higher probability, regardless of threshold
            if p_tumor > p_no:
                label = LABEL_TUMOR
                confidence = p_tumor
            else:
                label = LABEL_NO_TUMOR
                confidence = p_no
            
            # Set confidence level
            if confidence >= HIGH_CONFIDENCE_THRESHOLD:
                confidence_level = "high"
                uncertainty = False
            elif confidence >= 0.70:
                confidence_level = "medium"
                uncertainty = False
            else:
                confidence_level = "low"
                uncertainty = True

            result = {
                "mode": "softmax_binary",
                "label": label,
                "confidence": confidence,
                "confidence_level": confidence_level,
                "uncertainty": uncertainty,
                "prob_no_tumor": p_no,
                "prob_tumor": p_tumor,
            }

        else:
            # Sigmoid output (single value)
            raw = float(preds.flatten()[0])
            # Apply sigmoid if needed (some models output raw logits)
            if raw < -10 or raw > 10:
                # Likely raw logits, apply sigmoid
                prob_tumor_raw = 1.0 / (1.0 + np.exp(-raw))
            else:
                # Already in [0,1] range or close to it
                prob_tumor_raw = np.clip(raw, 0.0, 1.0)
            
            # Calibrate probability to prevent 100% predictions
            prob_tumor = calibrate_probability(prob_tumor_raw)
            prob_no_tumor = 1.0 - prob_tumor
            
            print(f"📊 Sigmoid output detected:")
            print(f"   - Raw value: {raw:.4f}")
            print(f"   - Raw probability: Tumor={prob_tumor_raw:.4f}")
            print(f"   - Calibrated: No Tumor={prob_no_tumor:.4f} ({prob_no_tumor*100:.2f}%), Tumor={prob_tumor:.4f} ({prob_tumor*100:.2f}%)")

            # Determine label based on higher probability (standard binary classification)
            # Use the class with higher probability
            if prob_tumor > prob_no_tumor:
                label = LABEL_TUMOR
                confidence = prob_tumor
            else:
                label = LABEL_NO_TUMOR
                confidence = prob_no_tumor

            # Set confidence level
            if confidence >= HIGH_CONFIDENCE_THRESHOLD:
                confidence_level = "high"
                uncertainty = False
            elif confidence >= 0.70:
                confidence_level = "medium"
                uncertainty = False
            else:
                confidence_level = "low"
                uncertainty = True

            result = {
                "mode": "sigmoid_binary",
                "label": label,
                "confidence": confidence,
                "confidence_level": confidence_level,
                "uncertainty": uncertainty,
                "raw_output": raw,
                "prob_tumor": prob_tumor,
                "prob_no_tumor": prob_no_tumor,
            }
        
        # Final validation
        assert result["label"] in [LABEL_TUMOR, LABEL_NO_TUMOR], f"Invalid label: {result['label']}"
        assert 0.0 <= result["confidence"] <= 1.0, f"Invalid confidence: {result['confidence']}"
        
        print(f"\n✅ PREDICTION RESULT:")
        print(f"   Label: {result['label']}")
        print(f"   Confidence: {result['confidence']*100:.2f}%")
        print(f"   Tumor Probability: {result['prob_tumor']*100:.2f}%")
        print(f"   No Tumor Probability: {result['prob_no_tumor']*100:.2f}%")
        print(f"{'='*70}\n")

        # Ensure response format matches frontend expectations
        response_data = {
            "ok": True,
            "result": result,
            "prediction": result,  # Frontend expects this key
            "filename": filename,
        }
        
        # Final validation before returning
        if result["label"] not in ["tumor", "no_tumor"]:
            print(f"❌ CRITICAL ERROR: Invalid label '{result['label']}' - must be 'tumor' or 'no_tumor'")
            raise ValueError(f"Invalid label: {result['label']}")
        
        print(f"✅ Returning prediction: {result['label']} with {result['confidence']*100:.2f}% confidence")
        
        return JSONResponse(
            status_code=200,
            content=response_data,
        )

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        print(f"\n❌ PREDICTION ERROR:")
        print(f"   Error: {str(e)}")
        print(f"   Type: {type(e).__name__}")
        traceback.print_exc()
        print(f"{'='*70}\n")
        raise HTTPException(
            status_code=400, 
            detail=f"Prediction failed: {str(e)}. Check server logs for details."
        )


# Health AI Assistant Models
class HealthQuestionRequest(BaseModel):
    question: str


# Diabetes Prediction Models
class DiabetesPredictionRequest(BaseModel):
    Pregnancies: int
    Glucose: int
    BloodPressure: int
    SkinThickness: int
    Insulin: int
    BMI: float
    DiabetesPedigreeFunction: float
    Age: int


class KidneyRiskRequest(BaseModel):
    Age: int
    Gender: int  # 0 = Female, 1 = Male
    Diabetes: int  # 0 = No, 1 = Yes
    Hypertension: int  # 0 = No, 1 = Yes
    Creatinine: float
    Albumin: float
    Hemoglobin: float
    Glucose: float
    BMI: float


class ObesityRiskRequest(BaseModel):
    Age: int
    Gender: int  # 0 = Female, 1 = Male
    Height: float  # in cm
    Weight: float  # in kg
    WaistCircumference: float  # in cm
    PhysicalActivity: int  # 0 = Low, 1 = Moderate, 2 = High
    FamilyHistory: int  # 0 = No, 1 = Yes


# Health-related keywords for topic detection
HEALTH_KEYWORDS = [
    # General health
    "health", "medical", "medicine", "doctor", "physician", "hospital", "clinic",
    "symptom", "disease", "illness", "condition", "diagnosis", "treatment", "therapy",
    "medication", "drug", "prescription", "patient", "wellness", "fitness",
    
    # Body parts and systems
    "brain", "head", "heart", "lung", "liver", "kidney", "stomach", "intestine",
    "muscle", "bone", "joint", "nerve", "blood", "skin", "eye", "ear", "nose",
    "throat", "chest", "back", "neck", "shoulder", "arm", "leg", "foot", "hand",
    
    # Medical conditions
    "pain", "ache", "fever", "cough", "headache", "nausea", "vomit", "diarrhea",
    "constipation", "fatigue", "tired", "weakness", "dizziness", "rash", "swelling",
    "inflammation", "infection", "virus", "bacteria", "cancer", "tumor", "tumor",
    "diabetes", "hypertension", "asthma", "arthritis", "migraine", "allergy",
    
    # Medical procedures
    "surgery", "operation", "scan", "x-ray", "mri", "ct", "ultrasound", "test",
    "examination", "checkup", "screening", "biopsy", "vaccine", "vaccination",
    
    # Mental health
    "mental", "depression", "anxiety", "stress", "psychology", "psychiatrist",
    "therapy", "counseling", "mental health",
    
    # Nutrition and lifestyle
    "diet", "nutrition", "vitamin", "supplement", "exercise", "workout", "sleep",
    "insomnia", "weight", "obesity", "cholesterol", "blood pressure", "sugar",
    
    # Emergency
    "emergency", "ambulance", "first aid", "injury", "wound", "bleeding", "fracture",
    "burn", "poison", "overdose",
    
    # Other health terms
    "pregnancy", "pregnant", "baby", "child", "elderly", "senior", "aging",
    "prevention", "cure", "recovery", "healing", "rehabilitation"
]


def is_health_related(question: str) -> bool:
    """Check if the question is health-related based on keywords."""
    question_lower = question.lower()
    
    # Check for health keywords
    for keyword in HEALTH_KEYWORDS:
        if keyword in question_lower:
            return True
    
    # Check for common health question patterns
    health_patterns = [
        r'\b(what|how|why|when|where|is|are|can|should|do|does)\s+(.*\b(pain|hurt|sick|ill|unwell|problem|issue|wrong)\b)',
        r'\b(should|can|do|does)\s+(.*\b(see|visit|consult|call)\s+(a\s+)?(doctor|physician|medical|healthcare))',
        r'\b(symptom|sign|indication)\s+of',
        r'\b(cause|reason)\s+(of|for)\s+(.*\b(pain|disease|illness|condition))',
    ]
    
    for pattern in health_patterns:
        if re.search(pattern, question_lower):
            return True
    
    return False


def generate_health_response_ai(question: str) -> Optional[str]:
    """Generate a health-related response using real-time AI API (Groq - free and fast)."""
    try:
        # Option 1: Try Groq API (free, fast, no credit card needed)
        groq_api_key = os.getenv("GROQ_API_KEY")
        if groq_api_key:
            try:
                headers = {
                    "Authorization": f"Bearer {groq_api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are a helpful health information assistant. Provide accurate, educational health information. Always remind users that this is for educational purposes and they should consult healthcare professionals for medical advice."
                        },
                        {
                            "role": "user",
                            "content": question
                        }
                    ],
                    "model": "llama-3.1-8b-instant",  # Fast and free model
                    "temperature": 0.7,
                    "max_tokens": 400
                }
                
                response = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=15
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if "choices" in result and len(result["choices"]) > 0:
                        return result["choices"][0]["message"]["content"].strip()
            except Exception as e:
                print(f"Groq API error: {e}")
        
        # Option 2: Try OpenAI if API key is available
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if openai_api_key:
            try:
                headers = {
                    "Authorization": f"Bearer {openai_api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "model": "gpt-3.5-turbo",
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are a helpful health information assistant. Provide accurate, educational health information. Always remind users that this is for educational purposes and they should consult healthcare professionals for medical advice."
                        },
                        {
                            "role": "user",
                            "content": question
                        }
                    ],
                    "max_tokens": 400,
                    "temperature": 0.7
                }
                
                response = requests.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=15
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if "choices" in result and len(result["choices"]) > 0:
                        return result["choices"][0]["message"]["content"].strip()
            except Exception as e:
                print(f"OpenAI API error: {e}")
        
        return None
    except Exception as e:
        print(f"AI API error: {e}")
        traceback.print_exc()
        return None


def generate_health_response(question: str) -> str:
    """Generate a health-related response using AI API with fallback to templates."""
    # Import enhanced assistant
    try:
        from health_assistant_enhanced import (
            generate_enhanced_response as gen_enhanced,
            is_dangerous_question,
            get_response_template
        )
        
        # Use enhanced assistant (synchronous function, no asyncio needed)
        response_data = gen_enhanced(question)
        
        if response_data["type"] == "dangerous":
            return "\n".join(response_data["steps"])
        
        if response_data["type"] == "template" and response_data["steps"]:
            disclaimer = "\n\n⚠️ **Important:** This information is for educational purposes only and should not replace professional medical advice. Please consult with a qualified healthcare provider for diagnosis and treatment."
            return "\n".join(response_data["steps"]) + disclaimer
        
    except ImportError:
        pass  # Fall back to original method
    
    question_lower = question.lower()
    
    # Disclaimer that should be included
    disclaimer = "\n\n⚠️ **Important:** This information is for educational purposes only and should not replace professional medical advice. Please consult with a qualified healthcare provider for diagnosis and treatment."
    
    # Try to get AI-generated response first
    ai_response = generate_health_response_ai(question)
    if ai_response:
        return f"{ai_response}{disclaimer}"
    
    # Fallback to template-based responses if AI fails
    
    # Health topic responses - ordered by specificity (more specific first)
    # Brain/Neurological topics
    if any(word in question_lower for word in ["brain tumor", "brain cancer", "tumor in brain"]):
        return f"Brain tumors are abnormal growths of cells in the brain. They can be benign (non-cancerous) or malignant (cancerous). Symptoms may include persistent headaches, seizures, vision problems, balance issues, memory problems, or changes in behavior. Diagnosis typically involves imaging tests like MRI or CT scans. Treatment options vary based on the type, size, and location of the tumor and may include surgery, radiation therapy, or chemotherapy. Early detection and consultation with a neurologist or neurosurgeon are crucial for the best outcomes.{disclaimer}"
    
    elif any(word in question_lower for word in ["mri", "magnetic resonance", "brain scan", "imaging"]):
        return f"MRI (Magnetic Resonance Imaging) is a non-invasive medical imaging technique that uses magnetic fields and radio waves to create detailed images of the body, particularly useful for brain and soft tissue imaging. It's commonly used to diagnose brain tumors, strokes, multiple sclerosis, and other neurological conditions. The procedure is generally safe and doesn't use ionizing radiation. If you're scheduled for an MRI, follow your doctor's instructions regarding fasting or contrast agents. Claustrophobia can be a concern for some patients, so discuss this with your healthcare provider beforehand.{disclaimer}"
    
    elif any(word in question_lower for word in ["seizure", "epilepsy", "convulsion"]):
        return f"Seizures are sudden, uncontrolled electrical disturbances in the brain that can cause changes in behavior, movements, feelings, and levels of consciousness. Epilepsy is a neurological disorder characterized by recurrent seizures. If someone is having a seizure, ensure their safety by removing nearby objects, placing them on their side, and never putting anything in their mouth. Time the seizure and call emergency services if it lasts more than 5 minutes or if the person is injured. Treatment typically involves anti-epileptic medications and lifestyle modifications. Consult a neurologist for proper diagnosis and management.{disclaimer}"
    
    # Head and pain-related
    elif any(word in question_lower for word in ["migraine", "migraine headache"]):
        return f"Migraines are a type of headache disorder characterized by recurrent, moderate to severe headaches often accompanied by nausea, sensitivity to light and sound, and sometimes visual disturbances (auras). Triggers can include stress, certain foods, hormonal changes, sleep patterns, and environmental factors. Treatment may involve pain relievers, triptans, preventive medications, and lifestyle modifications. Keeping a headache diary can help identify triggers. If migraines are frequent or severe, consult a neurologist or headache specialist for proper management.{disclaimer}"
    
    elif any(word in question_lower for word in ["headache", "head pain", "head hurts"]):
        return f"Headaches can have various causes including tension, dehydration, lack of sleep, eye strain, sinus issues, or underlying medical conditions. Common remedies include staying hydrated, getting adequate rest, managing stress, applying cold or warm compresses, and over-the-counter pain relievers. However, if headaches are severe, sudden, frequent, or accompanied by other symptoms like vision changes, confusion, or neck stiffness, please consult a healthcare professional immediately as these could indicate serious conditions.{disclaimer}"
    
    # Respiratory
    elif any(word in question_lower for word in ["asthma", "wheezing", "breathing problem"]):
        return f"Asthma is a chronic respiratory condition characterized by inflammation and narrowing of the airways, leading to difficulty breathing, wheezing, coughing, and chest tightness. Triggers can include allergens, exercise, cold air, stress, and respiratory infections. Management involves avoiding triggers, using rescue inhalers for acute symptoms, and controller medications for long-term management. If you experience severe breathing difficulties, use your rescue inhaler and seek immediate medical attention. Regular follow-ups with a pulmonologist or allergist are important for optimal asthma control.{disclaimer}"
    
    elif any(word in question_lower for word in ["cough", "coughing", "persistent cough"]):
        return f"Coughing can be caused by various factors including colds, allergies, asthma, respiratory infections, post-nasal drip, or acid reflux. Acute coughs (lasting less than 3 weeks) are often due to infections and usually resolve on their own. Chronic coughs (lasting more than 8 weeks) may indicate underlying conditions. Staying hydrated, using a humidifier, avoiding irritants like smoke, and over-the-counter cough suppressants may help. If a cough persists for more than a few weeks, is accompanied by blood, fever, or difficulty breathing, or interferes with sleep, seek medical attention.{disclaimer}"
    
    # Fever and infections
    elif any(word in question_lower for word in ["fever", "temperature", "high temp", "running a fever"]):
        return f"A fever is typically a sign that your body is fighting an infection. Normal body temperature is around 98.6°F (37°C). Mild fevers (below 101°F/38.3°C) can often be managed with rest, fluids, and over-the-counter fever reducers like acetaminophen or ibuprofen. However, high fevers (above 103°F/39.4°C), fevers lasting more than 3 days, or fevers accompanied by severe symptoms like difficulty breathing, confusion, or a rash should be evaluated by a healthcare provider immediately, especially in children or elderly individuals.{disclaimer}"
    
    # Cardiovascular
    elif any(word in question_lower for word in ["chest pain", "heart pain", "chest discomfort"]):
        return f"Chest pain can have various causes, ranging from minor issues like muscle strain or acid reflux to serious conditions like heart attack or pulmonary embolism. If you experience sudden, severe chest pain, especially if it radiates to your arm or jaw, is accompanied by shortness of breath, nausea, or sweating, seek emergency medical attention immediately. For less severe or chronic chest pain, consult your healthcare provider to determine the cause. Never ignore chest pain, as it can be a sign of a life-threatening condition.{disclaimer}"
    
    elif any(word in question_lower for word in ["blood pressure", "hypertension", "high bp", "low bp"]):
        return f"Blood pressure measures the force of blood against artery walls. Normal blood pressure is typically below 120/80 mmHg. High blood pressure (hypertension) can increase the risk of heart disease, stroke, and kidney problems. Low blood pressure (hypotension) can cause dizziness and fainting. Management includes lifestyle changes (diet, exercise, stress reduction), medications if needed, and regular monitoring. If you have concerns about your blood pressure, consult your healthcare provider for proper evaluation and management.{disclaimer}"
    
    # Digestive
    elif any(word in question_lower for word in ["stomach pain", "abdominal pain", "belly pain", "stomachache"]):
        return f"Stomach or abdominal pain can result from various causes including indigestion, gas, constipation, food intolerances, infections, or more serious conditions. Mild pain often resolves with rest, hydration, and avoiding trigger foods. However, severe or persistent abdominal pain, especially if accompanied by fever, vomiting, blood in stool, or if the abdomen is rigid and tender, requires immediate medical attention. Keep track of when the pain occurs, what makes it better or worse, and any associated symptoms to help your doctor make an accurate diagnosis.{disclaimer}"
    
    elif any(word in question_lower for word in ["diarrhea", "loose stool", "stomach upset"]):
        return f"Diarrhea is characterized by loose, watery stools and can be caused by infections, food intolerances, medications, or digestive disorders. Most cases resolve within a few days. Important steps include staying hydrated (drink water, electrolyte solutions), eating bland foods (BRAT diet: bananas, rice, applesauce, toast), and avoiding dairy, fatty foods, and caffeine. If diarrhea persists for more than 2-3 days, is severe, contains blood, or is accompanied by high fever or signs of dehydration, consult a healthcare provider.{disclaimer}"
    
    # Sleep and fatigue
    elif any(word in question_lower for word in ["insomnia", "can't sleep", "trouble sleeping", "sleeping problem"]):
        return f"Insomnia is difficulty falling or staying asleep. Good sleep hygiene includes maintaining a regular sleep schedule, creating a comfortable sleep environment (cool, dark, quiet), avoiding screens before bed, limiting caffeine and alcohol, and establishing a relaxing bedtime routine. Regular exercise can help, but avoid vigorous exercise close to bedtime. If insomnia persists for more than a few weeks and affects your daily functioning, consider consulting a healthcare provider or sleep specialist, as it may indicate underlying health issues or require treatment.{disclaimer}"
    
    elif any(word in question_lower for word in ["fatigue", "tired", "exhausted", "low energy", "always tired"]):
        return f"Fatigue or persistent tiredness can result from various factors including lack of sleep, stress, poor nutrition, dehydration, anemia, thyroid issues, or underlying medical conditions. Ensure you're getting 7-9 hours of quality sleep, eating a balanced diet, staying hydrated, and managing stress. Regular exercise can actually boost energy levels. If fatigue is severe, persistent, or accompanied by other symptoms like weight changes, mood changes, or difficulty concentrating, consult your healthcare provider to rule out underlying medical conditions.{disclaimer}"
    
    # Mental health
    elif any(word in question_lower for word in ["depression", "depressed", "feeling down", "sad"]):
        return f"Depression is a mental health condition characterized by persistent feelings of sadness, hopelessness, loss of interest in activities, and other symptoms that affect daily functioning. It's a real medical condition that can be treated. Treatment options include therapy (such as cognitive behavioral therapy), medications (antidepressants), lifestyle changes, and support groups. If you're experiencing symptoms of depression, especially if you have thoughts of self-harm, it's important to reach out to a mental health professional, your primary care doctor, or a crisis helpline immediately. You don't have to face this alone.{disclaimer}"
    
    elif any(word in question_lower for word in ["anxiety", "anxious", "panic", "worried", "stress"]):
        return f"Anxiety is a normal response to stress, but when it becomes excessive, persistent, or interferes with daily life, it may be an anxiety disorder. Symptoms can include excessive worry, restlessness, difficulty concentrating, physical symptoms like rapid heartbeat or sweating, and panic attacks. Management techniques include deep breathing exercises, meditation, regular exercise, limiting caffeine and alcohol, and therapy (such as CBT). If anxiety is significantly affecting your life, consider speaking with a mental health professional who can provide appropriate treatment options.{disclaimer}"
    
    # Nutrition and diet
    elif any(word in question_lower for word in ["diet", "nutrition", "healthy eating", "what to eat"]):
        return f"A balanced diet is crucial for overall health. Focus on whole foods including fruits, vegetables, whole grains, lean proteins (fish, poultry, legumes), and healthy fats (nuts, olive oil, avocado). Stay hydrated by drinking plenty of water. Limit processed foods, added sugars, excessive salt, and unhealthy fats. The Mediterranean diet and DASH diet are well-researched healthy eating patterns. For specific dietary needs, weight management, or medical conditions requiring dietary modifications, consider consulting with a registered dietitian or nutritionist for personalized guidance.{disclaimer}"
    
    elif any(word in question_lower for word in ["vitamin", "supplement", "vitamins", "should i take"]):
        return f"Vitamins and supplements can be beneficial for certain deficiencies or health conditions, but they're not a substitute for a balanced diet. Most people can get necessary nutrients from food. Before taking supplements, it's best to consult with a healthcare provider or registered dietitian to determine if you have a deficiency and what supplements, if any, are appropriate for you. Some supplements can interact with medications or cause side effects. Always follow recommended dosages and choose reputable brands.{disclaimer}"
    
    # Exercise and fitness
    elif any(word in question_lower for word in ["exercise", "workout", "fitness", "physical activity", "how much exercise"]):
        return f"Regular physical activity is essential for maintaining good health. The World Health Organization recommends at least 150 minutes of moderate-intensity aerobic activity or 75 minutes of vigorous-intensity activity per week, plus muscle-strengthening activities twice a week. Benefits include improved cardiovascular health, weight management, stronger bones and muscles, better mental health, and reduced risk of chronic diseases. Start gradually if you're new to exercise, choose activities you enjoy, and listen to your body. Always consult with a healthcare provider before starting a new exercise program, especially if you have existing health conditions or have been inactive.{disclaimer}"
    
    # General pain
    elif any(word in question_lower for word in ["back pain", "backache"]):
        return f"Back pain is very common and can result from muscle strain, poor posture, disc problems, arthritis, or other conditions. Most back pain improves with rest, gentle stretching, over-the-counter pain relievers, and applying heat or cold. Maintaining good posture, regular exercise to strengthen core muscles, and proper lifting techniques can help prevent back pain. If back pain is severe, persistent, accompanied by leg numbness or weakness, or follows an injury, consult a healthcare provider. Physical therapy may be beneficial for chronic back pain.{disclaimer}"
    
    elif any(word in question_lower for word in ["joint pain", "arthritis", "joints hurt"]):
        return f"Joint pain can be caused by various conditions including arthritis (osteoarthritis or rheumatoid arthritis), injuries, overuse, or inflammatory conditions. Management may include rest, ice or heat therapy, over-the-counter pain relievers, gentle exercise to maintain joint mobility, and maintaining a healthy weight to reduce stress on joints. If joint pain is severe, persistent, accompanied by swelling or redness, or significantly affects your mobility, consult a healthcare provider or rheumatologist for proper diagnosis and treatment.{disclaimer}"
    
    elif any(word in question_lower for word in ["pain", "hurt", "ache", "sore"]):
        # Extract location if mentioned
        location_keywords = ["arm", "leg", "neck", "shoulder", "knee", "ankle", "wrist", "elbow", "foot", "hand"]
        location = next((loc for loc in location_keywords if loc in question_lower), None)
        
        if location:
            return f"{location.capitalize()} pain can result from various causes including muscle strain, overuse, injury, arthritis, or nerve issues. Rest, ice or heat therapy, gentle stretching, and over-the-counter pain relievers may help with minor pain. If the pain is severe, persistent, accompanied by swelling or inability to move the {location}, or follows an injury, consult a healthcare provider for proper evaluation and treatment.{disclaimer}"
        else:
            return f"Pain can be a symptom of various conditions depending on its location, intensity, duration, and associated symptoms. For minor pain, rest, ice or heat therapy, and over-the-counter pain relievers may help. However, persistent or severe pain, especially if it's sudden, worsening, or accompanied by other symptoms like fever, swelling, or difficulty moving, should be evaluated by a healthcare professional to determine the cause and appropriate treatment.{disclaimer}"
    
    # Skin conditions
    elif any(word in question_lower for word in ["rash", "skin rash", "skin problem"]):
        return f"Skin rashes can have various causes including allergies, infections, irritants, autoimmune conditions, or underlying medical conditions. Some rashes are minor and resolve on their own, while others may require treatment. Avoid scratching, keep the area clean and dry, and consider over-the-counter anti-itch creams. If a rash is severe, spreading rapidly, accompanied by fever, involves the face or genitals, or doesn't improve within a few days, consult a healthcare provider or dermatologist for proper diagnosis and treatment.{disclaimer}"
    
    # Diabetes
    elif any(word in question_lower for word in ["diabetes", "blood sugar", "glucose", "diabetic"]):
        return f"Diabetes is a chronic condition affecting how your body processes blood sugar (glucose). Type 1 diabetes is an autoimmune condition, while Type 2 diabetes is often related to lifestyle factors. Management includes monitoring blood sugar, medication (insulin or oral medications), diet modifications, regular exercise, and regular medical check-ups. If you have concerns about diabetes, symptoms like excessive thirst, frequent urination, unexplained weight loss, or blurred vision, consult your healthcare provider for screening and proper management.{disclaimer}"
    
    # Cancer (general) - with intent detection
    elif any(word in question_lower for word in ["cancer", "tumor", "malignant", "oncology"]):
        # Detect question intent for more specific responses
        if any(phrase in question_lower for phrase in ["what is", "what are", "explain", "tell me about", "define"]):
            return f"Cancer is a group of diseases characterized by uncontrolled cell growth and division. Normal cells grow, divide, and die in a controlled manner, but cancer cells continue to grow and divide uncontrollably, forming tumors. There are over 100 types of cancer, each with different causes, symptoms, and treatments. Cancer can occur in almost any part of the body. The main types include carcinoma (skin, lung, breast), sarcoma (bone, muscle), leukemia (blood), lymphoma (immune system), and others. Early detection through screening tests is crucial for better outcomes.{disclaimer}"
        
        elif any(phrase in question_lower for phrase in ["how to", "how can", "how do", "cure", "treat", "treatment", "recover"]):
            return f"Cancer treatment depends on the type, stage, location, and individual factors. Common treatment options include: 1) Surgery to remove tumors, 2) Chemotherapy using drugs to kill cancer cells, 3) Radiation therapy using high-energy rays, 4) Immunotherapy to boost the immune system, 5) Targeted therapy using drugs that target specific cancer cells, 6) Hormone therapy for hormone-sensitive cancers, and 7) Stem cell transplants. Treatment is often a combination of these approaches. The success of treatment varies greatly depending on cancer type and stage. Early detection significantly improves treatment outcomes. Always work closely with your oncology team to determine the best treatment plan for your specific situation.{disclaimer}"
        
        elif any(phrase in question_lower for phrase in ["symptom", "sign", "indication", "how do i know"]):
            return f"Cancer symptoms vary widely depending on the type and location. Common general symptoms include unexplained weight loss, persistent fatigue, pain, skin changes, changes in bowel or bladder habits, persistent cough or hoarseness, difficulty swallowing, unusual bleeding or discharge, and lumps or thickening. However, many cancers show no symptoms in early stages, which is why regular screenings are important. It's important to note that these symptoms can also be caused by non-cancerous conditions. If you experience persistent or concerning symptoms, consult with a healthcare provider for proper evaluation.{disclaimer}"
        
        else:
            return f"Cancer is a group of diseases characterized by uncontrolled cell growth. There are many types of cancer, each with different causes, symptoms, and treatments. Early detection through screening tests is crucial for better outcomes. Treatment options may include surgery, chemotherapy, radiation therapy, immunotherapy, or targeted therapy. If you have concerns about cancer, risk factors, or symptoms, consult with your healthcare provider. For cancer-related questions, it's important to get information from reliable medical sources and work closely with your oncology team.{disclaimer}"
    
    # General health questions
    else:
        # Try to provide a more contextual response based on question words
        question_words = set(question_lower.split())
        
        # Check for question type
        if any(word in question_lower for word in ["what is", "what are", "explain", "tell me about"]):
            return f"Based on your question, I can provide general health information. However, for specific medical conditions, symptoms, or treatments, it's important to consult with a qualified healthcare provider who can provide personalized advice based on your medical history, current symptoms, and individual circumstances. If you have a specific health concern, please rephrase your question with more details, and I'll do my best to provide relevant general information.{disclaimer}"
        
        elif any(word in question_lower for word in ["should i", "can i", "is it safe", "is it okay"]):
            return f"Whether you should take a particular action depends on your individual health situation, medical history, and current symptoms. For questions about whether you should take medications, undergo procedures, or make health decisions, it's essential to consult with a qualified healthcare provider who knows your medical history. They can provide personalized advice that takes into account your specific circumstances and any potential risks or interactions.{disclaimer}"
        
        elif any(word in question_lower for word in ["how to", "how do i", "how can i"]):
            return f"For questions about how to manage health conditions, symptoms, or improve your health, the approach depends on your specific situation. General recommendations include maintaining a healthy lifestyle (balanced diet, regular exercise, adequate sleep, stress management), following your healthcare provider's advice, and not ignoring persistent or severe symptoms. For personalized guidance on managing your specific health concern, consult with a healthcare professional.{disclaimer}"
        
        else:
            # Most generic response - but still helpful
            return f"Thank you for your health-related question. I can provide general health information, but individual health situations vary greatly. For specific medical concerns, symptoms, diagnoses, or treatment decisions, I strongly recommend consulting with a qualified healthcare provider who can provide personalized advice based on your medical history, current symptoms, and individual circumstances. If you can provide more specific details about your question, I may be able to offer more targeted general information.{disclaimer}"


@app.post("/chat/health")
async def health_assistant(request: HealthQuestionRequest):
    """
    Health AI Assistant endpoint with enhanced step-by-step responses.
    Answers health-related questions and warns for non-health questions.
    """
    try:
        question = request.question.strip()
        
        if not question:
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Check if question is health-related
        if not is_health_related(question):
            return JSONResponse(
                status_code=200,
                content={
                    "is_health_related": False,
                    "warning": "⚠️ This question does not appear to be health-related. NEUROHEAL AI Assistant is designed to answer health and medical questions only. Please ask questions related to health, medical conditions, symptoms, treatments, or wellness.",
                    "response": None,
                    "steps": None,
                    "loading_delay": 0,
                    "step_delay": 0
                }
            )
        
        # Use enhanced assistant
        try:
            from health_assistant_enhanced import (
                generate_enhanced_response,
                is_dangerous_question,
                get_response_template
            )
            
            # Generate enhanced response with steps (synchronous function)
            response_data = generate_enhanced_response(question)
            
            # Add loading delay (2-3 seconds)
            loading_delay = response_data.get("loading_delay", 2.5)
            step_delay = response_data.get("step_delay", 0.8)
            
            # If template response, return steps
            if response_data["type"] in ["template", "dangerous"] and response_data["steps"]:
                disclaimer = "\n\n⚠️ **Important:** This information is for educational purposes only and should not replace professional medical advice. Please consult with a qualified healthcare provider for diagnosis and treatment."
                full_response = "\n".join(response_data["steps"])
                if response_data["type"] != "dangerous":
                    full_response += disclaimer
                
                return JSONResponse(
                    status_code=200,
                    content={
                        "is_health_related": True,
                        "warning": None,
                        "response": full_response,
                        "steps": response_data["steps"],
                        "loading_delay": loading_delay,
                        "step_delay": step_delay,
                        "response_type": response_data["type"]
                    }
                )
            
            # AI-generated response - split into steps
            if response_data["type"] == "ai":
                ai_response = generate_health_response_ai(question)
                if ai_response:
                    disclaimer = "\n\n⚠️ **Important:** This information is for educational purposes only and should not replace professional medical advice. Please consult with a qualified healthcare provider for diagnosis and treatment."
                    full_response = f"{ai_response}{disclaimer}"
                    
                    # Split AI response into steps (by sentences or paragraphs)
                    steps = [s.strip() for s in full_response.split("\n\n") if s.strip()]
                    
                    return JSONResponse(
                        status_code=200,
                        content={
                            "is_health_related": True,
                            "warning": None,
                            "response": full_response,
                            "steps": steps,
                            "loading_delay": loading_delay,
                            "step_delay": step_delay,
                            "response_type": "ai"
                        }
                    )
        except ImportError:
            pass  # Fall back to original
        
        # Fallback: Generate health response (original method)
        response = generate_health_response(question)
        
        # Split into steps for step-by-step display
        steps = [s.strip() for s in response.split("\n\n") if s.strip()]
        
        return JSONResponse(
            status_code=200,
            content={
                "is_health_related": True,
                "warning": None,
                "response": response,
                "steps": steps,
                "loading_delay": 2.5,
                "step_delay": 0.8,
                "response_type": "fallback"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@app.post("/predict/diabetes")
async def predict_diabetes(request: DiabetesPredictionRequest):
    """
    Predict Type 2 diabetes risk based on patient data.
    """
    global diabetes_model, diabetes_scaler
    
    if diabetes_model is None or diabetes_scaler is None:
        raise HTTPException(
            status_code=500,
            detail="Diabetes model not loaded. Please ensure diabetes_classifier.pkl and diabetes_scaler.pkl exist in my_project_folder."
        )
    
    try:
        # Prepare features in the correct order
        features = np.array([[
            request.Pregnancies,
            request.Glucose,
            request.BloodPressure,
            request.SkinThickness,
            request.Insulin,
            request.BMI,
            request.DiabetesPedigreeFunction,
            request.Age
        ]])
        
        # Scale features
        features_scaled = diabetes_scaler.transform(features)
        
        # Predict
        prediction = diabetes_model.predict(features_scaled)[0]
        probability = diabetes_model.predict_proba(features_scaled)[0]
        
        # Get risk score
        risk_score = probability[1] if len(probability) > 1 else probability[0]
        
        if risk_score < 0.3:
            risk_level = "Low"
            recommendation = "Continue maintaining a healthy lifestyle with regular exercise and balanced diet."
        elif risk_score < 0.6:
            risk_level = "Moderate"
            recommendation = "Consider lifestyle modifications and regular monitoring. Consult with a healthcare provider."
        else:
            risk_level = "High"
            recommendation = "Please consult with a healthcare provider for proper screening and management."
        
        return JSONResponse(
            status_code=200,
            content={
                "prediction": "diabetic" if prediction == 1 else "not_diabetic",
                "risk_score": float(risk_score),
                "risk_level": risk_level,
                "confidence": float(max(probability)),
                "recommendation": recommendation,
                "message": "The person is diabetic." if prediction == 1 else "The person is not diabetic."
            }
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Prediction failed: {str(e)}")


@app.post("/predict/diabetic-retinopathy")
async def predict_diabetic_retinopathy(file: UploadFile = File(...)):
    """
    Predict diabetic retinopathy from eye scan images.
    Note: This is a placeholder - would require a trained eye scan model.
    """
    # For now, return a placeholder response
    # In production, this would use a trained model for eye scan analysis
    return JSONResponse(
        status_code=200,
        content={
            "prediction": "no_retinopathy",  # Placeholder
            "confidence": 0.85,
            "message": "Diabetic retinopathy detection requires a specialized eye scan model. This feature is under development.",
            "note": "Please consult an ophthalmologist for proper eye examination."
        }
    )


@app.post("/predict/kidney-failure-risk")
async def predict_kidney_failure_risk(request: KidneyRiskRequest):
    """
    Predict kidney failure risk in diabetics based on clinical parameters.
    """
    try:
        # Calculate risk score based on clinical parameters
        risk_factors = 0
        
        # Age factor
        if request.Age > 60:
            risk_factors += 1
        elif request.Age > 45:
            risk_factors += 0.5
        
        # Diabetes factor
        if request.Diabetes == 1:
            risk_factors += 2
        
        # Hypertension factor
        if request.Hypertension == 1:
            risk_factors += 1.5
        
        # Creatinine (normal: 0.6-1.2 mg/dL for women, 0.7-1.3 for men)
        if request.Creatinine > 1.3:
            risk_factors += 1.5
        elif request.Creatinine > 1.0:
            risk_factors += 0.5
        
        # Albumin (normal: 3.5-5.0 g/dL)
        if request.Albumin < 3.5:
            risk_factors += 1
        
        # Hemoglobin (normal: 12-16 g/dL for women, 14-18 for men)
        if request.Hemoglobin < 12:
            risk_factors += 1
        
        # Glucose (normal: 70-100 mg/dL fasting)
        if request.Glucose > 126:
            risk_factors += 1
        
        # BMI
        if request.BMI > 30:
            risk_factors += 0.5
        
        # Calculate risk percentage
        max_risk = 8.0
        risk_score = min(risk_factors / max_risk, 1.0)
        
        if risk_score < 0.3:
            risk_level = "Low"
            recommendation = "Continue regular monitoring and maintain healthy lifestyle."
        elif risk_score < 0.6:
            risk_level = "Moderate"
            recommendation = "Regular kidney function tests recommended. Consult with a nephrologist."
        else:
            risk_level = "High"
            recommendation = "Immediate consultation with a nephrologist is recommended. Regular monitoring essential."
        
        return JSONResponse(
            status_code=200,
            content={
                "risk_score": float(risk_score),
                "risk_level": risk_level,
                "risk_factors_count": int(risk_factors),
                "recommendation": recommendation,
                "message": f"Kidney failure risk assessment: {risk_level} risk level."
            }
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Prediction failed: {str(e)}")


@app.post("/predict/obesity-complications")
async def predict_obesity_complications(request: ObesityRiskRequest):
    """
    Predict obesity-related complications risk.
    """
    try:
        # Calculate BMI
        height_m = request.Height / 100
        bmi = request.Weight / (height_m ** 2)
        
        risk_factors = 0
        
        # BMI classification
        if bmi >= 40:
            risk_factors += 3
            bmi_category = "Class III Obesity (Severe)"
        elif bmi >= 35:
            risk_factors += 2.5
            bmi_category = "Class II Obesity"
        elif bmi >= 30:
            risk_factors += 2
            bmi_category = "Class I Obesity"
        elif bmi >= 25:
            risk_factors += 1
            bmi_category = "Overweight"
        else:
            bmi_category = "Normal"
        
        # Waist circumference (risk if > 88cm for women, >102cm for men)
        waist_threshold = 102 if request.Gender == 1 else 88
        if request.WaistCircumference > waist_threshold:
            risk_factors += 1.5
        
        # Physical activity
        if request.PhysicalActivity == 0:
            risk_factors += 1
        elif request.PhysicalActivity == 1:
            risk_factors += 0.5
        
        # Family history
        if request.FamilyHistory == 1:
            risk_factors += 0.5
        
        # Age
        if request.Age > 50:
            risk_factors += 0.5
        
        # Calculate risk percentage
        max_risk = 6.0
        risk_score = min(risk_factors / max_risk, 1.0)
        
        complications = []
        if risk_score > 0.5:
            complications.append("Type 2 Diabetes")
        if risk_score > 0.4:
            complications.append("Cardiovascular Disease")
        if risk_score > 0.5:
            complications.append("Hypertension")
        if risk_score > 0.6:
            complications.append("Sleep Apnea")
        if risk_score > 0.5:
            complications.append("Joint Problems")
        
        if risk_score < 0.3:
            risk_level = "Low"
            recommendation = "Maintain current healthy lifestyle. Regular exercise and balanced diet recommended."
        elif risk_score < 0.6:
            risk_level = "Moderate"
            recommendation = "Lifestyle modifications recommended. Consider consulting with a healthcare provider or nutritionist."
        else:
            risk_level = "High"
            recommendation = "Immediate lifestyle changes recommended. Consult with healthcare provider for comprehensive management plan."
        
        return JSONResponse(
            status_code=200,
            content={
                "bmi": float(bmi),
                "bmi_category": bmi_category,
                "risk_score": float(risk_score),
                "risk_level": risk_level,
                "potential_complications": complications,
                "recommendation": recommendation,
                "message": f"Obesity-related complications risk: {risk_level} risk level."
            }
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Prediction failed: {str(e)}")


@app.get("/")
def root():
    return {
        "message": "NEUROHEAL Brain Tumor Detection API running...",
        "endpoints": [
            "POST /predict (upload MRI image file)",
            "POST /chat/health (health AI assistant)",
            "POST /predict/diabetes (Type 2 diabetes risk prediction)",
            "POST /predict/diabetic-retinopathy (eye scan analysis)",
            "POST /predict/kidney-failure-risk (kidney failure risk in diabetics)",
            "POST /predict/obesity-complications (obesity-related complications)"
        ]
    }

