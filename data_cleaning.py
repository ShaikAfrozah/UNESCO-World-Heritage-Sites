"""
data_cleaning.py
UNESCO World Heritage Sites (2019) - Data Cleaning & Preparation Script
Author: Abdullah Hashem
"""

import pandas as pd
import os

# ─────────────────────────────────────────────
# 1. LOAD DATA
# ─────────────────────────────────────────────
INPUT_FILE = "Data/whc-sites-2019.xlsx"
OUTPUT_FILE = "whc-sites-2019-cleaned.csv"

print("📂 Loading dataset...")
df = pd.read_excel(INPUT_FILE)

print(f"✅ Loaded {df.shape[0]} rows and {df.shape[1]} columns")
print(f"   Columns: {df.columns.tolist()}\n")

# ─────────────────────────────────────────────
# 2. INSPECT MISSING VALUES
# ─────────────────────────────────────────────
print("🔍 Missing values per column:")
missing = df.isnull().sum()
print(missing[missing > 0])
print()

# ─────────────────────────────────────────────
# 3. CLEAN: DANGER COLUMN → READABLE LABELS
# ─────────────────────────────────────────────
# danger: 1 = In Danger, 0 = Not in Danger
df["danger_label"] = df["danger"].map({1: "In Danger", 0: "Not in Danger"})
print("✅ Created 'danger_label' column")

# ─────────────────────────────────────────────
# 4. CLEAN: REGION — handle multi-region entries
# ─────────────────────────────────────────────
# Some sites span multiple regions (comma-separated); keep the first region for simplicity
df["region_primary"] = df["region"].apply(
    lambda x: x.split(",")[0].strip() if pd.notna(x) else "Unknown"
)
print("✅ Created 'region_primary' column (first region for multi-region sites)")

# ─────────────────────────────────────────────
# 5. CLEAN: DATE_INSCRIBED — ensure integer year
# ─────────────────────────────────────────────
df["date_inscribed"] = pd.to_numeric(df["date_inscribed"], errors="coerce").astype("Int64")
invalid_dates = df["date_inscribed"].isna().sum()
if invalid_dates:
    print(f"⚠️  {invalid_dates} rows have invalid/missing inscription dates")
else:
    print(f"✅ All inscription dates valid (range: {df['date_inscribed'].min()}–{df['date_inscribed'].max()})")

# ─────────────────────────────────────────────
# 6. CLEAN: COUNTRY — strip whitespace
# ─────────────────────────────────────────────
df["states_name"] = df["states_name"].str.strip()
print("✅ Stripped whitespace from 'states_name'")

# ─────────────────────────────────────────────
# 7. CLEAN: AREA — fill missing with median
# ─────────────────────────────────────────────
median_area = df["area_hectares"].median()
missing_area = df["area_hectares"].isna().sum()
df["area_hectares"] = df["area_hectares"].fillna(median_area)
print(f"✅ Filled {missing_area} missing 'area_hectares' values with median ({median_area:.2f} ha)")

# ─────────────────────────────────────────────
# 8. DROP UNNECESSARY COLUMNS
# ─────────────────────────────────────────────
cols_to_drop = ["rev_bis", "secondary_dates", "date_end", "justification"]
existing_drop = [c for c in cols_to_drop if c in df.columns]
df.drop(columns=existing_drop, inplace=True)
print(f"✅ Dropped columns: {existing_drop}")

# ─────────────────────────────────────────────
# 9. RENAME COLUMNS FOR CLARITY
# ─────────────────────────────────────────────
df.rename(columns={
    "states_name": "country",
    "name":        "site_name",
    "date_inscribed": "year_inscribed",
    "danger":      "in_danger",
    "region":      "region_full",
    "transboundary": "is_transboundary"
}, inplace=True)
print("✅ Renamed columns for clarity")

# ─────────────────────────────────────────────
# 10. FINAL SUMMARY
# ─────────────────────────────────────────────
print("\n📊 DATASET SUMMARY:")
print(f"   Total Sites   : {len(df)}")
print(f"   In Danger     : {df['in_danger'].sum()} ({df['in_danger'].mean()*100:.1f}%)")
print(f"   Not in Danger : {(df['in_danger'] == 0).sum()}")
print(f"   Countries     : {df['country'].nunique()}")
print(f"   Year Range    : {df['year_inscribed'].min()} – {df['year_inscribed'].max()}")
print(f"\n   Top 5 Countries by Site Count:")
print(df["country"].value_counts().head(5).to_string())

print(f"\n   Sites by Region:")
print(df["region_primary"].value_counts().to_string())

# ─────────────────────────────────────────────
# 11. SAVE CLEANED FILE
# ─────────────────────────────────────────────
df.to_csv(OUTPUT_FILE, index=False)
print(f"\n💾 Saved cleaned dataset → {OUTPUT_FILE}")
print("🎉 Data cleaning complete!")
