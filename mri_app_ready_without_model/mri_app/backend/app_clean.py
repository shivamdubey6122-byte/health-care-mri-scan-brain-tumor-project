# app.py – Binary Brain Tumor Classifier (yes/no, 128x128x1)

import io
import os
import traceback
import tempfile
import numpy as np

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from PIL import Image
import tensorflow as tf
from skimage.transform import resize
import pydicom
import nibabel as nib

# ---------------- CONFIG ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "my_project_folder")

# Fallback input size; will override from model
DEFAULT_IMG_SIZE = (128, 128)
DEFAULT_CHANNELS = 1  # this model uses grayscale

LABEL_NO_TUMOR = "no_tumor"
LABEL_TUMOR = "tumor"

# Conservative thresholds to reduce false positives
OPTIMAL_THRESHOLD = 0.65
LOW_CONFIDENCE_THRESHOLD = 0.60
MEDIUM_CONFIDENCE_THRESHOLD = 0.65
HIGH_CONFIDENCE_THRESHOLD = 0.75
# ----------------------------------------

app = FastAPI(title="Brain Tumor Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

model = None
IMG_SIZE = list(DEFAULT_IMG_SIZE)
CHANNELS = DEFAULT_CHANNELS


# ---------------- MODEL LOADING ----------------

@app.on_event("startup")
def load_model():
    """Load brain_tumor_classifier.keras model."""
    global model, IMG_SIZE, CHANNELS
    
    # Load brain tumor model
    try:
        print(f"🔍 Searching brain tumor model in: {MODEL_DIR}")

        model_file = None
        for root, _, files in os.walk(MODEL_DIR):
            for fname in files:
                low = fname.lower()
                if (low.endswith(".keras") or low.endswith(".h5")) and "brain_tumor_classifier" in low:
                    model_file = os.path.join(root, fname)
                    break
                if model_file is None and (low.endswith(".keras") or low.endswith(".h5")):
                    model_file = os.path.join(root, fname)
            if model_file:
                break

        if not model_file:
            print("⚠️  No brain_tumor_classifier.keras/.h5 found - brain tumor prediction will be unavailable")
        else:
            print(f"📦 Found brain tumor model: {model_file}")
            try:
                # Try loading normally first
                model = tf.keras.models.load_model(
                    model_file, 
                    compile=False, 
                    safe_mode=False
                )
            except (NotImplementedError, ValueError, TypeError) as load_error:
                error_msg = str(load_error)
                if "Lambda" in error_msg or "output_shape" in error_msg:
                    print(f"⚠️  Lambda layer issue detected")
                    print("   💡 Solution: Retrain model with updated code")
                    print("   📝 Run: python train_brain_tumor_model.py")
                    raise HTTPException(
                        status_code=500,
                        detail="Model loading failed due to Lambda layer. Please retrain the model: python train_brain_tumor_model.py"
                    )
                else:
                    print(f"❌ Unexpected error loading model: {load_error}")
                    raise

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
            _ = model.predict(dummy)
            print("✅ Brain tumor model loaded and warmed up.")

    except Exception as e:
        print("❌ Error loading brain tumor model:", e)
        traceback.print_exc()
        model = None


# ---------------- IMAGE HELPERS ----------------

def read_image_bytes_to_array(data: bytes) -> np.ndarray:
    """Read image; return numpy array (H, W) or (H, W, 3)."""
    with Image.open(io.BytesIO(data)) as im:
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
    """Preprocessing: convert to channels, resize, normalize."""
    arr = to_required_channels(arr)
    arr = resize(
        arr,
        (IMG_SIZE[0], IMG_SIZE[1], CHANNELS),
        preserve_range=True,
        anti_aliasing=True,
    ).astype(np.float32)
    arr = arr / 255.0
    return np.expand_dims(arr, axis=0)


# ---------------- PREDICT ENDPOINT ----------------

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """Binary detection: tumor / no_tumor. Works for: jpg/png/dcm/nii(.gz)"""
    global model
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded. Check server logs.")

    filename = (file.filename or "").lower()
    contents = await file.read()

    try:
        # Load image
        if filename.endswith(".dcm") or (len(contents) > 132 and contents[128:132] == b"DICM"):
            arr = pick_middle_slice(load_dicom_bytes(contents))
        elif filename.endswith(".nii") or filename.endswith(".nii.gz"):
            arr = pick_middle_slice(load_nifti_bytes(contents))
        else:
            try:
                arr = read_image_bytes_to_array(contents)
            except Exception as e:
                print(f"⚠️  Error reading image: {e}")
                try:
                    arr = pick_middle_slice(load_dicom_bytes(contents))
                except Exception as e2:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Could not load image. Supported: JPG, PNG, DICOM, NIfTI. Error: {str(e2)}"
                    )

        # Preprocess
        batch = preprocess_image(arr)

        # Predict
        preds = model.predict(batch, verbose=0)
        print(f"📊 MODEL OUTPUT: {preds}")

        # Handle different output formats
        if preds.ndim == 2 and preds.shape[0] == 1 and preds.shape[1] == 2:
            # Softmax output
            p_no, p_tumor = float(preds[0, 0]), float(preds[0, 1])
            
            confidence_level = "high"
            uncertainty = False
            
            if p_tumor >= OPTIMAL_THRESHOLD:
                label = LABEL_TUMOR
                confidence = p_tumor
                if p_tumor >= HIGH_CONFIDENCE_THRESHOLD:
                    confidence_level = "high"
                elif p_tumor >= 0.70:
                    confidence_level = "medium"
                else:
                    confidence_level = "low"
                    uncertainty = True
            else:
                label = LABEL_NO_TUMOR
                confidence = p_no
                if p_no >= 0.70:
                    confidence_level = "high"
                elif p_no >= 0.60:
                    confidence_level = "medium"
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
            # Sigmoid output
            raw = float(preds.flatten()[0])
            prob_tumor = 1.0 / (1.0 + np.exp(-raw))
            prob_no_tumor = 1.0 - prob_tumor

            confidence_level = "high"
            uncertainty = False
            
            if prob_tumor >= OPTIMAL_THRESHOLD:
                label = LABEL_TUMOR
                confidence = prob_tumor
                if prob_tumor >= HIGH_CONFIDENCE_THRESHOLD:
                    confidence_level = "high"
                elif prob_tumor >= 0.70:
                    confidence_level = "medium"
                else:
                    confidence_level = "low"
                    uncertainty = True
            else:
                label = LABEL_NO_TUMOR
                confidence = prob_no_tumor
                if prob_no_tumor >= 0.70:
                    confidence_level = "high"
                elif prob_no_tumor >= 0.60:
                    confidence_level = "medium"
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

        return JSONResponse(
            status_code=200,
            content={
                "ok": True,
                "result": result,
                "prediction": result,
                "filename": filename,
            },
        )

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Prediction failed: {e}")


@app.get("/")
def root():
    return {
        "message": "MRI Brain Tumor Binary Detection API running...",
        "endpoint": "POST /predict (upload MRI image file)"
    }

