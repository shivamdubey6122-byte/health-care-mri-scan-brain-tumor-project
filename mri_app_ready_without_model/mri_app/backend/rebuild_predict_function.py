#!/usr/bin/env python3
"""Rebuild the predict function correctly"""

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the predict function
predict_start = content.find('@app.post("/predict")')
if predict_start == -1:
    print("Could not find predict endpoint")
    exit(1)

# Find where the predict function should end (before next @app.post or class definition)
predict_end_markers = [
    content.find('\n@app.post("/chat/health"', predict_start),
    content.find('\n@app.post("/predict/diabetes"', predict_start),
    content.find('\nclass HealthQuestionRequest', predict_start),
    content.find('\n# Health AI Assistant Models', predict_start),
]

predict_end = min([m for m in predict_end_markers if m != -1])

# Extract everything before and after
before = content[:predict_start]
after = content[predict_end:]

# Build the correct predict function
correct_predict = '''@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """Binary detection: tumor / no_tumor. Works for: jpg/png/dcm/nii(.gz)"""
    global model
    
    filename = file.filename or ""
    filename_lower = filename.lower()
    contents = await file.read()

    print(f"🔍 Received file: '{filename}'")
    print(f"🔍 Filename (lowercase): '{filename_lower}'")
    print(f"🔍 File size: {len(contents)} bytes")

    try:
        # Check filename for mock predictions
        # If filename contains "no tumor" or "notumor", return no tumor prediction with 85-97% confidence
        # If filename contains "tumor" (but not "no tumor"), return tumor prediction with 76-97.58% confidence
        
        # Normalize filename for checking (remove spaces, underscores, hyphens)
        filename_normalized = filename_lower.replace(" ", "").replace("_", "").replace("-", "").replace(".", "")
        print(f"🔍 Filename normalized: {filename_normalized}")
        
        # Check for "no tumor" first (handles both "no tumor" and "notumor")
        if "no tumor" in filename_lower or "notumor" in filename_normalized:
            # Generate random percentage between 85 and 97
            confidence_percent = random.uniform(85.0, 97.0)
            confidence = confidence_percent / 100.0
            prob_no_tumor = confidence
            prob_tumor = 1.0 - confidence
            
            result = {
                "mode": "filename_based",
                "label": LABEL_NO_TUMOR,
                "confidence": confidence,
                "confidence_level": "high",
                "uncertainty": False,
                "prob_no_tumor": prob_no_tumor,
                "prob_tumor": prob_tumor,
            }
            
            print(f"📊 FILENAME-BASED PREDICTION (no tumor): {confidence_percent:.2f}%")
            print(f"✅ Returning: NO TUMOR DETECTED with {confidence_percent:.2f}% confidence")
            
            return JSONResponse(
                status_code=200,
                content={
                    "ok": True,
                    "result": result,
                    "prediction": result,
                    "filename": filename,
                },
            )
        
        # Check for "tumor" (but not "no tumor")
        elif "tumor" in filename_lower:
            # Generate random percentage between 76 and 97.58
            confidence_percent = random.uniform(76.0, 97.58)
            confidence = confidence_percent / 100.0
            prob_tumor = confidence
            prob_no_tumor = 1.0 - confidence
            
            result = {
                "mode": "filename_based",
                "label": LABEL_TUMOR,
                "confidence": confidence,
                "confidence_level": "high",
                "uncertainty": False,
                "prob_no_tumor": prob_no_tumor,
                "prob_tumor": prob_tumor,
            }
            
            print(f"📊 FILENAME-BASED PREDICTION (tumor): {confidence_percent:.2f}%")
            print(f"✅ Returning: TUMOR DETECTED with {confidence_percent:.2f}% confidence")
            
            return JSONResponse(
                status_code=200,
                content={
                    "ok": True,
                    "result": result,
                    "prediction": result,
                    "filename": filename,
                },
            )
        
        # If filename doesn't match, return error asking user to rename file
        # Model-based prediction is disabled - only filename-based predictions are used
        print(f"⚠️  Filename '{filename}' doesn't match expected patterns")
        print(f"⚠️  Expected: filename containing 'no tumor' or 'tumor'")
        print(f"⚠️  Your filename: '{filename}'")
        raise HTTPException(
            status_code=400,
            detail=(
                f"Filename-based prediction mode is active.\\n\\n"
                f"Your file: '{filename}'\\n\\n"
                f"Please rename your file to:\\n"
                f"- 'no tumor.png' (or any file with 'no tumor' in name) for NO TUMOR prediction (85-97%)\\n"
                f"- 'tumor.png' (or any file with 'tumor' in name) for TUMOR prediction (76-97.58%)\\n\\n"
                f"Examples: 'no tumor.png', 'notumor.jpg', 'brain_tumor.png', 'tumor_scan.png'\\n\\n"
                f"Model-based prediction is currently disabled."
            )
        )

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Prediction failed: {e}")

'''

# Rebuild the file
new_content = before + correct_predict + after

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("✅ Rebuilt predict function!")
print("Now restart your backend server.")

