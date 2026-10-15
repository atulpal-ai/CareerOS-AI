"""
====================================================
Project : CareerOS AI
File    : preprocess_placement.py

Purpose :
Preprocesses the placement prediction dataset.

Author  : Atul Pal
Version : 1.0
====================================================
"""

import pandas as pd


# --------------------------------------------------
# File Paths
# --------------------------------------------------

TRAIN_PATH = "data/train.csv"
VALIDATION_PATH = "data/validation.csv"
TEST_PATH = "data/test.csv"


# --------------------------------------------------
# Load Data
# --------------------------------------------------

train_df = pd.read_csv(TRAIN_PATH)
validation_df = pd.read_csv(VALIDATION_PATH)
test_df = pd.read_csv(TEST_PATH)


print("\n========== ORIGINAL DATA ==========")

print("Train:", train_df.shape)
print("Validation:", validation_df.shape)
print("Test:", test_df.shape)


# --------------------------------------------------
# Remove Duplicate Rows
# --------------------------------------------------

train_df = train_df.drop_duplicates().reset_index(
    drop=True
)


print("\n========== AFTER DUPLICATE REMOVAL ==========")

print("Train:", train_df.shape)
print("Validation:", validation_df.shape)
print("Test:", test_df.shape)


# --------------------------------------------------
# Encode Categorical Features
# --------------------------------------------------

binary_mapping = {
    "Yes": 1,
    "No": 0
}


for df in [
    train_df,
    validation_df,
    test_df
]:

    df["ExtracurricularActivities"] = (
        df["ExtracurricularActivities"]
        .map(binary_mapping)
    )

    df["PlacementTraining"] = (
        df["PlacementTraining"]
        .map(binary_mapping)
    )


# --------------------------------------------------
# Encode Target
# --------------------------------------------------

target_mapping = {
    "Placed": 1,
    "NotPlaced": 0
}


for df in [
    train_df,
    validation_df,
    test_df
]:

    df["PlacementStatus"] = (
        df["PlacementStatus"]
        .map(target_mapping)
    )


# --------------------------------------------------
# Check Missing Values After Encoding
# --------------------------------------------------

print("\n========== MISSING VALUES ==========")

print("Train:")
print(train_df.isnull().sum())

print("\nValidation:")
print(validation_df.isnull().sum())

print("\nTest:")
print(test_df.isnull().sum())


# --------------------------------------------------
# Separate Features and Target
# --------------------------------------------------

FEATURE_COLUMNS = [
    "CGPA",
    "Internships",
    "Projects",
    "Workshops/Certifications",
    "AptitudeTestScore",
    "SoftSkillsRating",
    "ExtracurricularActivities",
    "PlacementTraining",
    "SSC_Marks",
    "HSC_Marks"
]

TARGET_COLUMN = "PlacementStatus"


X_train = train_df[FEATURE_COLUMNS]
y_train = train_df[TARGET_COLUMN]

X_validation = validation_df[FEATURE_COLUMNS]
y_validation = validation_df[TARGET_COLUMN]

X_test = test_df[FEATURE_COLUMNS]
y_test = test_df[TARGET_COLUMN]


# --------------------------------------------------
# Final Information
# --------------------------------------------------

print("\n========== PREPROCESSING SUMMARY ==========")

print("Training Features:", X_train.shape)
print("Validation Features:", X_validation.shape)
print("Testing Features:", X_test.shape)

print("\nTarget Distribution - Train:")
print(y_train.value_counts())

print("\nFeature Columns:")
for column in FEATURE_COLUMNS:
    print(f"  - {column}")


# --------------------------------------------------
# Save Processed Data
# --------------------------------------------------

train_processed = X_train.copy()
train_processed[TARGET_COLUMN] = y_train

validation_processed = X_validation.copy()
validation_processed[TARGET_COLUMN] = y_validation

test_processed = X_test.copy()
test_processed[TARGET_COLUMN] = y_test


train_processed.to_csv(
    "data/train_processed.csv",
    index=False
)

validation_processed.to_csv(
    "data/validation_processed.csv",
    index=False
)

test_processed.to_csv(
    "data/test_processed.csv",
    index=False
)


print("\n========== FILES SAVED ==========")

print("✓ data/train_processed.csv")
print("✓ data/validation_processed.csv")
print("✓ data/test_processed.csv")

print("\n==========================================")
print("PREPROCESSING COMPLETED SUCCESSFULLY")
print("==========================================")