"""
Gesture Model Training Script
Trains a Random Forest classifier on collected gesture data.

Requirements:
- pandas
- scikit-learn

Install: pip install pandas scikit-learn
"""

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pickle
import os

# Check if data file exists
CSV_FILE = 'gesture_data.csv'
MODEL_FILE = 'gesture_classifier.pkl'

if not os.path.exists(CSV_FILE):
    print(f"Error: {CSV_FILE} not found!")
    print("Please run 'collect_gesture_data.py' first to collect training data.")
    exit(1)

print("=" * 60)
print("Gesture Model Training")
print("=" * 60)

# --- Load Data ---
print(f"\nLoading data from {CSV_FILE}...")
df = pd.read_csv(CSV_FILE)

# Check if we have data
if len(df) == 0:
    print("Error: No data found in CSV file!")
    print("Please collect data using 'collect_gesture_data.py' first.")
    exit(1)

print(f"Loaded {len(df)} samples")
print(f"Features: {len(df.columns) - 1}")

# Check label distribution
print("\nLabel distribution:")
print(df['label'].value_counts().sort_index())

# Separate features (X) and labels (y)
X = df.drop('label', axis=1)
y = df['label']

# Check if we have enough samples per class
min_samples = df['label'].value_counts().min()
if min_samples < 10:
    print(f"\nWarning: Some gestures have less than 10 samples!")
    print("Consider collecting more data for better accuracy.")

# --- Split Data ---
print("\nSplitting data (80% train, 20% test)...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Training samples: {len(X_train)}")
print(f"Test samples: {len(X_test)}")

# --- Initialize and Train Model ---
print("\nTraining Random Forest classifier...")
print("This may take a few moments...")

model = RandomForestClassifier(
    n_estimators=100,      # Number of trees
    random_state=42,       # For reproducibility
    max_depth=20,          # Maximum depth of trees
    min_samples_split=5,   # Minimum samples to split
    n_jobs=-1              # Use all CPU cores
)

model.fit(X_train, y_train)
print("Training complete!")

# --- Evaluate Model ---
print("\nEvaluating model...")
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"\nTest Accuracy: {accuracy * 100:.2f}%")

# Detailed classification report
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Confusion matrix
print("\nConfusion Matrix:")
cm = confusion_matrix(y_test, y_pred)
print(cm)

# Feature importance (top 10)
print("\nTop 10 Most Important Features:")
feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)
print(feature_importance.head(10))

# --- Save Model ---
print(f"\nSaving model to {MODEL_FILE}...")
with open(MODEL_FILE, 'wb') as f:
    pickle.dump(model, f)
print(f"Model saved successfully!")

print("\n" + "=" * 60)
print("Training Complete!")
print("=" * 60)
print(f"Model file: {MODEL_FILE}")
print(f"Test Accuracy: {accuracy * 100:.2f}%")
print("\nYou can now use the model in 'virtual_mouse_advanced.py'")
print("The program will automatically detect and use the trained model.")

