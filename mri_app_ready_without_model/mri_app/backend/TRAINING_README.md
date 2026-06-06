# Brain Tumor Model Training Guide

This guide will help you train a brain tumor classification model for the MRI app.

## Prerequisites

1. Install required packages:
```bash
pip install tensorflow scikit-learn pillow numpy
```

2. Download a brain tumor MRI dataset. Here are some options:

### Option 1: Kaggle Dataset (Recommended)
1. Go to: https://www.kaggle.com/datasets/masoudnickparvar/brain-tumor-mri-dataset
2. Download the dataset
3. Extract it to: `mri_app/backend/brain_tumor_data/`
4. Expected structure:
   ```
   brain_tumor_data/
   ├── Training/
   │   ├── no_tumor/  (or similar name)
   │   └── tumor/      (or similar name)
   └── Testing/
   ```

### Option 2: Alternative Dataset
You can use any brain tumor MRI dataset with the following structure:
- Images organized in folders by class (tumor/no_tumor)
- Supported formats: .jpg, .jpeg, .png, .bmp, .tiff
- Images will be automatically resized to 64x64 grayscale

## Training the Model

Run the training script:

```bash
cd mri_app/backend
python train_brain_tumor_model.py
```

The script will:
1. Load images from the dataset
2. Preprocess them (resize to 64x64, convert to grayscale, normalize)
3. Train a CNN model
4. Save the model as `brain_tumor_classifier.keras` in `my_project_folder/`

## Model Architecture

The model uses:
- 3 convolutional blocks with max pooling
- Dropout for regularization
- Binary classification output (sigmoid activation)
- Adam optimizer with learning rate scheduling

## Training Parameters

- Image size: 64x64 pixels
- Channels: 1 (grayscale)
- Batch size: 32
- Epochs: 20 (with early stopping)
- Validation split: 20%

You can modify these in `train_brain_tumor_model.py` if needed.

## Output

After training, you'll get:
- `brain_tumor_classifier.keras` - Final trained model
- `brain_tumor_classifier_best.keras` - Best model during training (if early stopping triggered)

The model will be automatically used by the FastAPI backend when you start the server.

## Troubleshooting

### "No images found" error
- Check that your dataset is in the correct location
- Verify folder names contain "tumor" or "no_tumor" (case-insensitive)
- Ensure images are in supported formats

### Out of memory errors
- Reduce BATCH_SIZE in the training script
- Reduce IMG_SIZE (though 64x64 is already quite small)
- Use fewer training images

### Low accuracy
- Ensure you have enough training data (recommended: 1000+ images per class)
- Check data quality and labeling
- Increase training epochs
- Adjust model architecture

