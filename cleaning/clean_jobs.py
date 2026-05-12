import glob
import json
from pathlib import Path

import pandas as pd

RAW_FILES = sorted(glob.glob("data/raw/*.json"))
if not RAW_FILES:
    raise FileNotFoundError("No raw JSON files found in data/raw/")

latest_file = RAW_FILES[-1]
print(f"Reading: {latest_file}")

with open(latest_file, encoding="utf-8") as raw_file:
    raw_data = json.load(raw_file)

if isinstance(raw_data, list):
    df = pd.DataFrame(raw_data)
else:
    df = pd.read_json(latest_file)

print("Before Cleaning:")
print(df.head())

if "skills" not in df.columns:
    df["skills"] = ""


def normalize_skills(value):
    if isinstance(value, list):
        return ", ".join(str(item).strip() for item in value if str(item).strip())
    if pd.isna(value):
        return ""
    return str(value).strip()


df["skills"] = df["skills"].apply(normalize_skills)

# Handle missing values
if "company" not in df.columns:
    df["company"] = ""
if "position" not in df.columns:
    df["position"] = ""
if "location" not in df.columns:
    df["location"] = ""


df["company"] = df["company"].fillna("Unknown Company")
df["position"] = df["position"].fillna("Unknown Position")
df["location"] = df["location"].fillna("Remote")

# Standardize text
for column in ["company", "position", "location", "skills"]:
    df[column] = df[column].astype(str).str.strip().str.lower()

# Remove duplicates using cleaned fields
subset = ["company", "position", "location", "skills"]
existing = [col for col in subset if col in df.columns]
df = df.drop_duplicates(subset=existing, keep="first").reset_index(drop=True)

output_path = Path("data/processed/cleaned_jobs.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print(f"Cleaned data saved to: {output_path}")
print("After Cleaning:")
print(df.head())
