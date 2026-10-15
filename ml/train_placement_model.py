"""
====================================================
Project : CareerOS AI
File    : train_placement_model.py

Purpose :
Trains and compares multiple Machine Learning models
for student placement prediction.

Models :
1. Logistic Regression
2. Random Forest
3. Gradient Boosting

Author  : Atul Pal
Version : 1.0
====================================================
"""

import os
import joblib
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.ensemble import GradientBoostingClassifier

from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)


# --------------------------------------------------
# File Paths
# --------------------------------------------------

TRAIN_PATH = "data/train_processed.csv"
VALIDATION_PATH = "data/validation_processed.csv"


# --------------------------------------------------
# Load Processed Data
# --------------------------------------------------

train_df = pd.read_csv(TRAIN_PATH)
validation_df = pd.read_csv(VALIDATION_PATH)


# --------------------------------------------------
# Feature / Target Separation
# --------------------------------------------------

TARGET_COLUMN = "PlacementStatus"

X_train = train_df.drop(
    columns=[TARGET_COLUMN]
)

y_train = train_df[TARGET_COLUMN]

X_validation = validation_df.drop(
    columns=[TARGET_COLUMN]
)

y_validation = validation_df[TARGET_COLUMN]


# --------------------------------------------------
# Display Dataset Information
# --------------------------------------------------

print("\n========== MODEL TRAINING DATA ==========")

print(
    "Training Shape:",
    X_train.shape
)

print(
    "Validation Shape:",
    X_validation.shape
)

print(
    "Number of Features:",
    X_train.shape[1]
)

print("\nFeatures:")

for feature in X_train.columns:

    print(f"  - {feature}")


# --------------------------------------------------
# Define Models
# --------------------------------------------------

models = {

    "Logistic Regression": Pipeline(
        steps=[
            (
                "scaler",
                StandardScaler()
            ),
            (
                "model",
                LogisticRegression(
                    max_iter=1000,
                    random_state=42
                )
            )
        ]
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=3,
        random_state=42
    )
}


# --------------------------------------------------
# Evaluation Function
# --------------------------------------------------

def evaluate_model(
    model,
    X_data,
    y_data
):

    predictions = model.predict(
        X_data
    )

    probabilities = model.predict_proba(
        X_data
    )[:, 1]

    accuracy = accuracy_score(
        y_data,
        predictions
    )

    precision = precision_score(
        y_data,
        predictions,
        zero_division=0
    )

    recall = recall_score(
        y_data,
        predictions,
        zero_division=0
    )

    f1 = f1_score(
        y_data,
        predictions,
        zero_division=0
    )

    roc_auc = roc_auc_score(
        y_data,
        probabilities
    )

    return {
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1,
        "ROC-AUC": roc_auc
    }


# --------------------------------------------------
# Train & Evaluate Models
# --------------------------------------------------

results = {}

print("\n========== MODEL TRAINING ==========")

for model_name, model in models.items():

    print(
        f"\nTraining: {model_name}"
    )

    model.fit(
        X_train,
        y_train
    )

    validation_metrics = evaluate_model(
        model,
        X_validation,
        y_validation
    )

    results[model_name] = {
        "model": model,
        "metrics": validation_metrics
    }

    print(
        f"Accuracy  : "
        f"{validation_metrics['Accuracy']:.4f}"
    )

    print(
        f"Precision : "
        f"{validation_metrics['Precision']:.4f}"
    )

    print(
        f"Recall    : "
        f"{validation_metrics['Recall']:.4f}"
    )

    print(
        f"F1 Score  : "
        f"{validation_metrics['F1 Score']:.4f}"
    )

    print(
        f"ROC-AUC   : "
        f"{validation_metrics['ROC-AUC']:.4f}"
    )


# --------------------------------------------------
# Compare Models
# --------------------------------------------------

print("\n========== MODEL COMPARISON ==========")

comparison_rows = []

for model_name, result in results.items():

    metrics = result["metrics"]

    comparison_rows.append(
        {
            "Model": model_name,
            "Accuracy": metrics["Accuracy"],
            "Precision": metrics["Precision"],
            "Recall": metrics["Recall"],
            "F1 Score": metrics["F1 Score"],
            "ROC-AUC": metrics["ROC-AUC"]
        }
    )


comparison_df = pd.DataFrame(
    comparison_rows
)

comparison_df = comparison_df.sort_values(
    by="F1 Score",
    ascending=False
)

print(
    comparison_df.to_string(
        index=False
    )
)


# --------------------------------------------------
# Select Best Model
# --------------------------------------------------

best_model_name = comparison_df.iloc[0]["Model"]

best_model = results[
    best_model_name
]["model"]


print(
    "\n========== BEST MODEL =========="
)

print(
    f"Selected Model: {best_model_name}"
)


# --------------------------------------------------
# Create Models Directory
# --------------------------------------------------

os.makedirs(
    "models",
    exist_ok=True
)


# --------------------------------------------------
# Save Best Model
# --------------------------------------------------

MODEL_PATH = (
    "models/placement_model.pkl"
)

joblib.dump(
    best_model,
    MODEL_PATH
)


# --------------------------------------------------
# Save Model Comparison
# --------------------------------------------------

comparison_df.to_csv(
    "models/model_comparison.csv",
    index=False
)


# --------------------------------------------------
# Final Output
# --------------------------------------------------

print(
    f"\n✓ Model saved to: "
    f"{MODEL_PATH}"
)

print(
    "✓ Model comparison saved to: "
    "models/model_comparison.csv"
)

print("\n==========================================")
print("MODEL TRAINING COMPLETED SUCCESSFULLY")
print("==========================================")