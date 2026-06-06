"""
Diabetes Prediction Model Training Script
Trains a binary classifier to predict diabetes based on patient data.
"""

import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
import joblib
import pickle

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "my_project_folder")
DIABETES_MODEL_PATH = os.path.join(MODEL_DIR, "diabetes_classifier.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "diabetes_scaler.pkl")

# Features for diabetes prediction
FEATURES = [
    'Pregnancies',
    'Glucose',
    'BloodPressure',
    'SkinThickness',
    'Insulin',
    'BMI',
    'DiabetesPedigreeFunction',
    'Age'
]


def generate_synthetic_dataset():
    """
    Generate a synthetic diabetes dataset for training.
    In production, you would use a real dataset.
    """
    np.random.seed(42)
    n_samples = 1000
    
    # Generate synthetic data with realistic ranges
    data = {
        'Pregnancies': np.random.randint(0, 18, n_samples),
        'Glucose': np.random.randint(50, 200, n_samples),
        'BloodPressure': np.random.randint(40, 120, n_samples),
        'SkinThickness': np.random.randint(0, 100, n_samples),
        'Insulin': np.random.randint(0, 850, n_samples),
        'BMI': np.random.uniform(15.0, 50.0, n_samples),
        'DiabetesPedigreeFunction': np.random.uniform(0.08, 2.5, n_samples),
        'Age': np.random.randint(20, 85, n_samples),
    }
    
    df = pd.DataFrame(data)
    
    # Create target variable based on realistic relationships
    # Higher glucose, BMI, age, and pedigree function increase diabetes risk
    risk_score = (
        (df['Glucose'] > 140).astype(int) * 3 +
        (df['BMI'] > 30).astype(int) * 2 +
        (df['Age'] > 45).astype(int) * 1 +
        (df['DiabetesPedigreeFunction'] > 1.0).astype(int) * 2 +
        (df['BloodPressure'] > 90).astype(int) * 1
    )
    
    # Convert risk score to binary (0 = no diabetes, 1 = diabetes)
    df['Outcome'] = (risk_score >= 4).astype(int)
    
    # Add some randomness
    noise = np.random.random(n_samples) < 0.15
    df.loc[noise, 'Outcome'] = 1 - df.loc[noise, 'Outcome']
    
    return df


def load_or_create_dataset():
    """
    Try to load dataset from CSV, or generate synthetic data.
    """
    dataset_path = os.path.join(BASE_DIR, "diabetes_dataset.csv")
    
    if os.path.exists(dataset_path):
        print(f"📊 Loading dataset from {dataset_path}")
        df = pd.read_csv(dataset_path)
        # Ensure we have the right columns
        required_cols = FEATURES + ['Outcome']
        if all(col in df.columns for col in required_cols):
            return df[required_cols]
        else:
            print("⚠️  Dataset missing required columns, generating synthetic data")
    else:
        print("📊 No dataset found, generating synthetic training data")
        print(f"   To use your own dataset, place it at: {dataset_path}")
    
    return generate_synthetic_dataset()


def train_diabetes_model():
    """Main training function."""
    print("🚀 Starting Diabetes Prediction Model Training")
    print("=" * 60)
    
    # Setup directories
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    # Load or create dataset
    df = load_or_create_dataset()
    
    print(f"\n📊 Dataset Statistics:")
    print(f"   Total samples: {len(df)}")
    print(f"   No Diabetes: {len(df[df['Outcome'] == 0])}")
    print(f"   Diabetes: {len(df[df['Outcome'] == 1])}")
    print(f"   Features: {', '.join(FEATURES)}")
    
    # Prepare features and target
    X = df[FEATURES].values
    y = df['Outcome'].values
    
    # Split into train and test sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\n📊 Train set: {len(X_train)} samples")
    print(f"📊 Test set: {len(X_test)} samples")
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Create and train model
    print("\n🏗️  Training Random Forest Classifier...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        class_weight='balanced'  # Handle class imbalance
    )
    
    model.fit(X_train_scaled, y_train)
    
    # Evaluate model
    print("\n📊 Evaluating model...")
    y_pred = model.predict(X_test_scaled)
    y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
    
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    
    print(f"\n📈 Overall Metrics:")
    print(f"   Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"   Precision: {precision:.4f}")
    print(f"   Recall: {recall:.4f}")
    print(f"   F1-Score: {f1:.4f}")
    
    print(f"\n📊 Per-Class Performance:")
    print(classification_report(y_test, y_pred, target_names=['No Diabetes', 'Diabetes']))
    
    print(f"\n📋 Confusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print(f"   True Negatives (No Diabetes): {cm[0][0]}")
    print(f"   False Positives: {cm[0][1]}")
    print(f"   False Negatives: {cm[1][0]}")
    print(f"   True Positives (Diabetes): {cm[1][1]}")
    
    # Calculate per-class accuracy
    no_diabetes_accuracy = cm[0][0] / (cm[0][0] + cm[0][1]) if (cm[0][0] + cm[0][1]) > 0 else 0
    diabetes_accuracy = cm[1][1] / (cm[1][0] + cm[1][1]) if (cm[1][0] + cm[1][1]) > 0 else 0
    
    print(f"\n🎯 Class-Specific Accuracy:")
    print(f"   No Diabetes Accuracy: {no_diabetes_accuracy:.4f} ({no_diabetes_accuracy*100:.2f}%)")
    print(f"   Diabetes Accuracy: {diabetes_accuracy:.4f} ({diabetes_accuracy*100:.2f}%)")
    
    # Feature importance
    print(f"\n🔍 Feature Importance:")
    feature_importance = pd.DataFrame({
        'Feature': FEATURES,
        'Importance': model.feature_importances_
    }).sort_values('Importance', ascending=False)
    
    for _, row in feature_importance.iterrows():
        print(f"   {row['Feature']}: {row['Importance']:.4f}")
    
    # Save model and scaler
    print(f"\n💾 Saving model...")
    joblib.dump(model, DIABETES_MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    
    print(f"✅ Model saved to: {DIABETES_MODEL_PATH}")
    print(f"✅ Scaler saved to: {SCALER_PATH}")
    
    print("\n🎉 Training completed successfully!")
    return model, scaler


if __name__ == "__main__":
    try:
        model, scaler = train_diabetes_model()
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        import traceback
        traceback.print_exc()

