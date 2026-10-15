"""
====================================================
Project : CareerOS AI
File    : evaluate_placement_model.py

Purpose :
Evaluates the trained placement prediction model
on the completely unseen test dataset.

Author  : Atul Pal
Version : 1.0
====================================================
"""

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)


# --------------------------------------------------
# File Paths
# --------------------------------------------------

MODEL_PATH = "models/placement_model.pkl"
TEST_PATH = "data/test_processed.csv"


# --------------------------------------------------
# Load Model
# --------------------------------------------------

print("\n========== LOADING MODEL ==========")

model = joblib.load(MODEL_PATH)

print("✓ Trained model loaded successfully")


# --------------------------------------------------
# Load Test Data
# --------------------------------------------------

test_df = pd.read_csv(TEST_PATH)

TARGET_COLUMN = "PlacementStatus"

X_test = test_df.drop(
    columns=[TARGET_COLUMN]
)

y_test = test_df[TARGET_COLUMN]


print("\n========== TEST DATA ==========")

print(
    "Test Shape:",
    X_test.shape
)


# --------------------------------------------------
# Generate Predictions
# --------------------------------------------------

predictions = model.predict(
    X_test
)

probabilities = model.predict_proba(
    X_test
)[:, 1]


# --------------------------------------------------
# Calculate Metrics
# --------------------------------------------------

accuracy = accuracy_score(
    y_test,
    predictions
)

precision = precision_score(
    y_test,
    predictions,
    zero_division=0
)

recall = recall_score(
    y_test,
    predictions,
    zero_division=0
)

f1 = f1_score(
    y_test,
    predictions,
    zero_division=0
)

roc_auc = roc_auc_score(
    y_test,
    probabilities
)


# --------------------------------------------------
# Display Metrics
# --------------------------------------------------

print("\n========== FINAL TEST PERFORMANCE ==========")

print(
    f"Accuracy  : {accuracy:.4f}"
)

print(
    f"Precision : {precision:.4f}"
)

print(
    f"Recall    : {recall:.4f}"
)

print(
    f"F1 Score  : {f1:.4f}"
)

print(
    f"ROC-AUC   : {roc_auc:.4f}"
)


# --------------------------------------------------
# Confusion Matrix
# --------------------------------------------------

cm = confusion_matrix(
    y_test,
    predictions
)

print("\n========== CONFUSION MATRIX ==========")

print(
    "                 Predicted"
)

print(
    "              NotPlaced  Placed"
)

print(
    f"Actual NotPlaced   {cm[0][0]:4d}     {cm[0][1]:4d}"
)

print(
    f"Actual Placed      {cm[1][0]:4d}     {cm[1][1]:4d}"
)


# --------------------------------------------------
# Classification Report
# --------------------------------------------------

print("\n========== CLASSIFICATION REPORT ==========")

print(
    classification_report(
        y_test,
        predictions,
        target_names=[
            "NotPlaced",
            "Placed"
        ],
        zero_division=0
    )
)


# --------------------------------------------------
# Test Prediction Distribution
# --------------------------------------------------

print("\n========== PREDICTION DISTRIBUTION ==========")

prediction_counts = pd.Series(
    predictions
).value_counts()

print(
    f"NotPlaced (0): "
    f"{prediction_counts.get(0, 0)}"
)

print(
    f"Placed (1): "
    f"{prediction_counts.get(1, 0)}"
)


# --------------------------------------------------
# Save Test Results
# --------------------------------------------------

test_results = X_test.copy()

test_results["Actual"] = y_test

test_results["Predicted"] = predictions

test_results["Placement_Probability"] = (
    probabilities * 100
).round(2)

test_results.to_csv(
    "models/test_predictions.csv",
    index=False
)


print(
    "\n✓ Test predictions saved to:"
)

print(
    "  models/test_predictions.csv"
)


print("\n==========================================")
print("FINAL MODEL EVALUATION COMPLETED")
print("==========================================")