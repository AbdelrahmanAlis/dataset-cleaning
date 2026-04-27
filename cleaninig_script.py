# clean_sales_records.py

import re
from pathlib import Path

import pandas as pd


INPUT_FILE = "raw_sales_records_uncleaned.csv"
OUTPUT_CSV = "cleaned_sales_records.csv"
OUTPUT_XLSX = "cleaned_sales_records.xlsx"
SUMMARY_FILE = "cleaning_summary.txt"


def normalize_city(value: str) -> str:
    if pd.isna(value):
        return "Unknown"

    text = str(value).strip().lower()
    text = re.sub(r"\s+", " ", text)

    city_map = {
        "cairo": "Cairo",
        "cairo city": "Cairo",
        "caïro": "Cairo",
        "cairo ": "Cairo",
        "giza": "Giza",
        "giza city": "Giza",
        "el giza": "Giza",
        "al giza": "Giza",
        "giza ": "Giza",
        "alexandria": "Alexandria",
        "alex": "Alexandria",
        "alex ": "Alexandria",
        "alexandria ": "Alexandria",
    }

    return city_map.get(text, text.title())


def parse_date(value):
    """
    Normalize mixed date formats to YYYY-MM-DD.
    For ambiguous dates like 04/05/2026, this uses day-first parsing.
    """
    if pd.isna(value) or str(value).strip() == "":
        return pd.NaT

    return pd.to_datetime(value, errors="coerce", dayfirst=True)


def fill_missing_sales_amount(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fill missing Sales_Amount values using the median by Product.
    If a product median is not available, use the overall median.
    """
    df = df.copy()

    df["Sales_Amount"] = pd.to_numeric(df["Sales_Amount"], errors="coerce")

    overall_median = df["Sales_Amount"].median()

    def fill_group(group):
        median_value = group["Sales_Amount"].median()
        if pd.isna(median_value):
            median_value = overall_median
        group["Sales_Amount"] = group["Sales_Amount"].fillna(median_value)
        return group

    df = df.groupby("Product", group_keys=False).apply(fill_group)
    df["Sales_Amount"] = df["Sales_Amount"].round(2)

    return df


def clean_data(input_file: str) -> pd.DataFrame:
    df = pd.read_csv(input_file)

    # Strip extra spaces from all string-like columns
    for col in df.columns:
        df[col] = df[col].astype(str).str.strip()

    # Restore real missing values after string conversion
    df = df.replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})

    # Standardize city names
    df["City"] = df["City"].apply(normalize_city)

    # Clean customer and product text fields
    df["Customer_Name"] = df["Customer_Name"].astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
    df["Product"] = df["Product"].astype(str).str.replace(r"\s+", " ", regex=True).str.strip()

    # Remove duplicate transaction records
    # First remove duplicate Transaction_ID entries, then any fully duplicated rows
    df = df.drop_duplicates(subset=["Transaction_ID"], keep="first")
    df = df.drop_duplicates(keep="first")

    # Fill missing sales amounts
    df = fill_missing_sales_amount(df)

    # Standardize date format to YYYY-MM-DD
    df["Date"] = df["Date"].apply(parse_date)
    df = df.dropna(subset=["Date"])  # remove rows that could not be parsed
    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")

    # Reorder columns
    df = df[["Transaction_ID", "Customer_Name", "City", "Product", "Sales_Amount", "Date"]]

    # Optional: sort by date then transaction ID
    df = df.sort_values(by=["Date", "Transaction_ID"]).reset_index(drop=True)

    return df


def create_summary(original_df: pd.DataFrame, cleaned_df: pd.DataFrame) -> str:
    original_rows = len(original_df)

    # Count duplicates by Transaction_ID in original file
    duplicate_txn_count = original_df.duplicated(subset=["Transaction_ID"]).sum()

    # Count missing sales amounts in original file
    missing_sales_count = pd.to_numeric(original_df["Sales_Amount"], errors="coerce").isna().sum()

    # Count city variants in original file
    city_variants = sorted(original_df["City"].astype(str).str.strip().unique().tolist())

    summary = f"""Cleaning Summary Report
========================

Original rows: {original_rows}
Cleaned rows: {len(cleaned_df)}

Changes made:
- Removed duplicate transaction records: {duplicate_txn_count}
- Filled missing sales amount values: {missing_sales_count}
- Standardized city names to: Cairo, Alexandria, Giza
- Unified date format to: YYYY-MM-DD

Original city variants found:
{", ".join(city_variants)}

Filling method:
- Missing Sales_Amount values were filled using the median sales amount for the same Product.
- If a product group had no valid amount, the overall median was used.

Output files:
- {OUTPUT_CSV}
- {OUTPUT_XLSX}
"""
    return summary


def main():
    input_path = Path(INPUT_FILE)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

    original_df = pd.read_csv(input_path)
    cleaned_df = clean_data(INPUT_FILE)

    # Export CSV
    cleaned_df.to_csv(OUTPUT_CSV, index=False)

    # Export Excel
    with pd.ExcelWriter(OUTPUT_XLSX, engine="openpyxl") as writer:
        cleaned_df.to_excel(writer, index=False, sheet_name="Cleaned_Data")

    # Write summary report
    summary_text = create_summary(original_df, cleaned_df)
    with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
        f.write(summary_text)

    print("Done successfully.")
    print(f"Saved: {OUTPUT_CSV}")
    print(f"Saved: {OUTPUT_XLSX}")
    print(f"Saved: {SUMMARY_FILE}")


if __name__ == "__main__":
    main()