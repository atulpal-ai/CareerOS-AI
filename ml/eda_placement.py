"""
====================================================
Project : CareerOS AI
File    : eda_placement.py

Purpose :
Performs initial Exploratory Data Analysis (EDA)
on the placement prediction dataset.

Author  : Atul Pal
Version : 1.0
====================================================
"""

import pandas as pd


# --------------------------------------------------
# Load Dataset
# --------------------------------------------------

TRAIN_PATH = "data/train.csv"
VALIDATION_PATH = "data/validation.csv"
TEST_PATH = "data/test.csv"


train_df = pd.read_csv(TRAIN_PATH)
validation_df = pd.read_csv(VALIDATION_PATH)
test_df = pd.read_csv(TEST_PATH)


# --------------------------------------------------
# Dataset Shape
# --------------------------------------------------

print("\n========== DATASET SHAPE ==========")

print("Train:", train_df.shape)
print("Validation:", validation_df.shape)
print("Test:", test_df.shape)


# --------------------------------------------------
# Column Information
# --------------------------------------------------

print("\n========== COLUMNS ==========")

print(train_df.columns.tolist())


# --------------------------------------------------
# First Five Rows
# --------------------------------------------------

print("\n========== SAMPLE DATA ==========")

print(train_df.head())


# --------------------------------------------------
# Data Types
# --------------------------------------------------

print("\n========== DATA TYPES ==========")

print(train_df.dtypes)


# --------------------------------------------------
# Missing Values
# --------------------------------------------------

print("\n========== MISSING VALUES ==========")

print(train_df.isnull().sum())


# --------------------------------------------------
# Duplicate Rows
# --------------------------------------------------

print("\n========== DUPLICATES ==========")

print("Train duplicates:", train_df.duplicated().sum())

print(
    "Validation duplicates:",
    validation_df.duplicated().sum()
)

print(
    "Test duplicates:",
    test_df.duplicated().sum()
)


# --------------------------------------------------
# Target Distribution
# --------------------------------------------------

print("\n========== TARGET DISTRIBUTION ==========")

TARGET_COLUMN = "PlacementStatus"

if TARGET_COLUMN in train_df.columns:

    print(
        train_df[TARGET_COLUMN].value_counts()
    )

    print("\nTarget Percentage:")

    print(
        train_df[TARGET_COLUMN]
        .value_counts(normalize=True)
        .mul(100)
        .round(2)
    )

else:

    print(
        f"WARNING: '{TARGET_COLUMN}' column "
        "not found."
    )


# --------------------------------------------------
# Numerical Summary
# --------------------------------------------------

print("\n========== NUMERICAL SUMMARY ==========")

print(
    train_df.describe(
        include="all"
    )
)


print("\n======================================")
print("EDA COMPLETED")
print("======================================")

print("\n========== CATEGORICAL VALUES ==========")

for column in [
    "ExtracurricularActivities",
    "PlacementTraining",
    "PlacementStatus"
]:
    print(f"\n{column}:")
    print(train_df[column].value_counts())