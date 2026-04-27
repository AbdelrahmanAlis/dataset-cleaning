# Sales Data Cleaning Project

## Overview
This project demonstrates a complete data cleaning workflow for a raw sales dataset.  
The dataset contains multiple real-world data quality issues such as inconsistent city names, missing values, duplicate records, and mixed date formats.

The goal is to clean and standardize the dataset and export it into a structured Excel/CSV format, along with a summary report.

---

## Dataset Description

**File:** `raw_sales_records_uncleaned.csv`  
**Total Rows:** 70  

### Issues in the dataset:
- Inconsistent city names:
  - Examples: `cairo`, `Cairo City`, `CAIRO`, `Alex`, `Giza City`, `El Giza`
- Missing values:
  - Some `Sales_Amount` fields are empty
- Duplicate records:
  - Repeated `Transaction_ID` entries
- Inconsistent date formats:
  - Examples: `04/05/2026`, `2026/03/02`, `2026-3-4`, `07-08-2026`

---

## Project Requirements

- Clean and standardize city names (Cairo, Alexandria, Giza)
- Remove duplicate transaction records
- Fill missing sales amount values
- Ensure consistent date format (`YYYY-MM-DD`)
- Export cleaned dataset
- Provide a summary report

---

## Solution Approach

### 1. Data Cleaning Steps

#### City Standardization
All city variations are mapped to:
- Cairo
- Alexandria
- Giza

#### Duplicate Removal
- Removed duplicates based on `Transaction_ID`
- Removed fully duplicated rows

#### Missing Values Handling
- Converted `Sales_Amount` to numeric
- Filled missing values using:
  - Median per `Product`
  - Fallback to overall median if needed

#### Date Normalization
- Converted all date formats using `pandas.to_datetime()`
- Standardized to: `YYYY-MM-DD`
- Dropped invalid/unparsable dates

---

## Project Structure
