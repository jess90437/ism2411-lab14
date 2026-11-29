"""
SELF-ASSESSMENT REFLECTION
1. Most ambiguous decision (drop, fill, or flag): Filling missing numeric values 
   is the most ambiguous because substituting a mean or median can distort real 
   variance or hide underlying data-entry bugs. On real data, I would want to know 
   the source system's logging rules, whether missing values mean zero or an 
   unrecorded transaction, and how downstream stakeholders use those columns.

2. Comment clarity: Every comment in this script explains not only what operation 
   is being performed, but the business and data-integrity reason behind it (such 
   as why missing IDs must be dropped, why negative revenues are kept as returns, 
   and why 9,999 quantities are removed as placeholder errors).

3. Most unexpected finding from describe(): Seeing a maximum quantity_sold of 
   9,999 alongside negative unit prices/revenues stood out immediately—it revealed 
   that the dataset mixes valid customer returns (negative values) with manual 
   placeholder test entries (9,999) that would severely skew averages if left in.
"""

import pandas as pd

# --- Exercise 1 ---
df = pd.read_csv("data/messy_sales.csv")
print("--- Exercise 1: Info & Missing Counts ---")
print(df.info())
print("\nMissing values per column:\n", df.isnull().sum())

"""
EXERCISE 1 DATA QUALITY OBSERVATIONS:
1. Column naming & missingness: Several columns have spaces/capital letters and 
   missing values (e.g., Order ID, Order Date, Unit Price, Quantity Sold, and 
   Customer ID all have non-null counts below the 4,800 total rows).
2. Mismatched data types: 'Order Date' is stored as object (string) instead of 
   datetime64 because of mixed date formats and text entries like 'TBD'.
3. Currency formatting as text: 'Unit Price' is stored as object (string) instead 
   of float64 because values include '$' signs and commas (e.g., '$1,299.00').
"""

# --- Exercise 2 ---
# Standardize column names to lowercase with underscores so they are clean and predictable to reference
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
print("\n--- Exercise 2: Standardized Columns ---")
print(df.columns.tolist())

# --- Exercise 3 ---
print("\n--- Exercise 3: Handle Missing Values ---")
print("Shape before dropping missing IDs/dates:", df.shape)

# Drop rows missing essential identifiers (order_id or order_date) because a transaction 
# without an ID or date cannot be audited or placed on a timeline
df = df.dropna(subset=["order_id", "order_date"])

# Fill missing numeric values with the column mean to preserve overall distribution 
# without losing valid transaction rows (first strip '$' and ',' from unit_price so mean can be computed)
df["unit_price"] = (
    df["unit_price"].astype(str).str.replace("$", "", regex=False).str.replace(",", "", regex=False)
)
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
df["unit_price"] = df["unit_price"].fillna(df["unit_price"].mean())
df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].mean())

print("Shape after dropping essential-column rows:", df.shape)
print("Remaining missing values:\n", df.isnull().sum())

# --- Exercise 4 ---
print("\n--- Exercise 4: Fix Types & Add Revenue ---")
# Convert order_date to datetime; unparseable formats or text like 'TBD' become NaT
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
print("Dates converted to NaT:", df["order_date"].isnull().sum())

# Ensure unit_price is float and quantity_sold is integer for accurate math
df["unit_price"] = df["unit_price"].astype(float)
df["quantity_sold"] = df["quantity_sold"].round().astype(int)

# Calculate total line-item revenue rounded to 2 decimal places for Lab 15 charts
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
print(df.dtypes)

# --- Exercise 5 ---
print("\n--- Exercise 5: Check & Remove Duplicates ---")
print("Duplicate rows found:", df.duplicated().sum())
# Remove exact duplicate rows so transactions are not double-counted in revenue totals
df = df.drop_duplicates()
print("Shape after removing duplicates:", df.shape)

# --- Exercise 6 ---
print("\n--- Exercise 6: Summary Statistics ---")
print(df.describe())

"""
EXERCISE 6 SUSPICIOUS STATISTICS & BUSINESS EXPLANATIONS:
1. Absurdly high max in quantity_sold (9,999): A quantity of 9,999 is far above 
   normal retail order sizes and pulls the mean noticeably above the median (50%). 
   Business explanation: 9,999 is a classic manual placeholder/dummy code entered 
   when an exact quantity was unknown, not a real customer purchase.
2. Negative values in unit_price and revenue: Min unit_price and min revenue are 
   negative. Business explanation: These represent legitimate product returns/refunds 
   where money was credited back to customers, so they must be kept for accurate net sales.
"""

# Drop placeholder 9,999 quantity rows because they represent dummy data-entry placeholders rather than real orders
df = df[df["quantity_sold"] != 9999]
print("Shape after removing 9,999 placeholder rows:", df.shape)

# --- Exercise 7 ---
print("\n--- Exercise 7: Save & Verify CSV Reload ---")
# Export cleaned dataset without the pandas row index
df.to_csv("data/clean_sales.csv", index=False)

# Reload normally to confirm CSV stores dates as plain text (object)
check_plain = pd.read_csv("data/clean_sales.csv")
print("\nPlain read_csv info (order_date is object):")
print(check_plain.info())

# Reload with parse_dates so order_date comes back as datetime64 (same pattern for Lab 15)
check_parsed = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
print("\nParsed read_csv info (order_date is datetime64):")
print(check_parsed.info())