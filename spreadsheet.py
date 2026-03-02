"""
spreadsheet.py

Final Project - Option 1: Data Analysis and Visualization

Dataset: products100.csv  (100 product records)

This program:
- Loads the product CSV using pandas
- Cleans the data (fills missing values, drops incomplete rows)
- Lets the user:
    1. View statistics for a numeric column
    2. View a frequency table for any column
    3. Write a statistics report for selected numeric columns to a text file

It demonstrates:
- User interaction (menu + input)
- Multiple functions beyond main()
- Loops and conditionals
- File reading and writing
- Simple data cleaning
"""

import pandas as pd


# -------------------- Data Loading -------------------- #

def load_dataset(filename : str) -> pd.DataFrame:
    """
    Load a CSV file into a pandas DataFrame.
    Returns an empty DataFrame if the file cannot be found or read.
    """
    try:
        df = pd.read_csv("products100.csv")
        return df
    except FileNotFoundError:
        print(f"Error: Could not find file '{"products100.csv"}'.")
        return pd.DataFrame()
    except Exception as e:
        print(f"Error while reading '{"products100.csv"}': {e}")
        return pd.DataFrame()


# -------------------- Data Cleaning -------------------- #

def clean_product_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the product dataset.

    Inspired by your contacts_messy draft:
    - Convert numeric columns and fill missing numeric values
    - Fill missing text columns with general defaults
    - Drop rows with missing important values (like Name)
    """

    if df.empty:
        return df

    # Numeric columns: convert to numbers and fill missing values
    numeric_cols = ["Price", "Stock", "Index", "Internal ID"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "Price" in df.columns:
        df["Price"] = df["Price"].fillna(df["Price"].mean())

    if "Stock" in df.columns:
        df["Stock"] = df["Stock"].fillna(df["Stock"].median())

    if "Index" in df.columns:
        df["Index"] = df["Index"].fillna(-1)

    if "Internal ID" in df.columns:
        df["Internal ID"] = df["Internal ID"].fillna(-1)

    # Text columns: fill missing with defaults
    text_defaults = {
        "Name": "Unknown Product",
        "Description": "No description available.",
        "Brand": "Unknown Brand",
        "Category": "Uncategorized",
        "Currency": "Unknown",
        "Color": "Unknown",
        "Size": "Unknown",
        "Availability": "unknown"
    }

    for col, default in text_defaults.items():
        if col in df.columns:
            df[col] = df[col].fillna(default)

    # Drop rows with no meaningful Name (important identifier)
    if "Name" in df.columns:
        df = df.dropna(subset=["Name"])
        df = df[df["Name"].str.strip() != ""]

    return df


# -------------------- Statistics Functions -------------------- #

def compute_numeric_stats(df: pd.DataFrame, column_name: str):
    """
    Compute statistics for a numeric column.

    Returns a dictionary with:
    - count, mean, median, min, max, stdev, unique_count, q1, q3

    Returns None if column is missing or has no numeric data.
    """
    if column_name not in df.columns:
        print(f"Column '{column_name}' not found in the dataset.")
        return None

    series = pd.to_numeric(df[column_name], errors="coerce").dropna()

    if series.empty:
        print(f"No numeric data found in column '{column_name}'.")
        return None

    stats = {
        "count": int(series.count()),
        "mean": float(series.mean()),
        "median": float(series.median()),
        "min": float(series.min()),
        "max": float(series.max()),
        "stdev": float(series.std(ddof=0)),   # population std dev
        "unique_count": int(series.nunique()),
        "q1": float(series.quantile(0.25)),
        "q3": float(series.quantile(0.75)),
    }
    return stats


def display_stats(column_name: str, stats: dict) -> None:
    """Pretty-print numeric statistics to the console."""
    if stats is None:
        return

    print(f"\nStatistics for '{column_name}':")
    print(f"  Count:         {stats['count']}")
    print(f"  Mean:          {stats['mean']:.2f}")
    print(f"  Median:        {stats['median']:.2f}")
    print(f"  Min:           {stats['min']:.2f}")
    print(f"  Max:           {stats['max']:.2f}")
    print(f"  Std Deviation: {stats['stdev']:.2f}")
    print(f"  Unique values: {stats['unique_count']}")
    print(f"  1st Quartile:  {stats['q1']:.2f}")
    print(f"  3rd Quartile:  {stats['q3']:.2f}")


def get_frequency_table(df: pd.DataFrame, column_name: str, max_rows: int = 20):
    """
    Return a frequency table (value counts) for any column.
    If the column does not exist, returns None.

    max_rows limits how many rows are shown in the console.
    """
    if column_name not in df.columns:
        print(f"Column '{column_name}' not found in the dataset.")
        return None

    freq = df[column_name].value_counts(dropna=False)

    if len(freq) > max_rows:
        print(f"(Showing first {max_rows} of {len(freq)} unique values)\n")
        return freq.head(max_rows)

    return freq


def display_frequency_table(column_name: str, freq_series) -> None:
    """Print the frequency table to the console."""
    if freq_series is None:
        return

    print(f"\nFrequency table for '{column_name}':")
    print("-" * 40)
    for value, count in freq_series.items():
        print(f"{repr(value)}: {count}")


def write_report(df: pd.DataFrame, columns: list, filename: str) -> None:
    """
    Write a text report of numeric statistics for selected columns.

    Uses compute_numeric_stats() for each column.
    """
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("Product Data Analysis Report\n")
            f.write("============================\n\n")

            for col in columns:
                stats = compute_numeric_stats(df, col)
                if stats is None:
                    f.write(f"Column '{col}': No numeric data or column not found.\n\n")
                    continue

                f.write(f"Statistics for '{col}':\n")
                f.write(f"  Count:         {stats['count']}\n")
                f.write(f"  Mean:          {stats['mean']:.2f}\n")
                f.write(f"  Median:        {stats['median']:.2f}\n")
                f.write(f"  Min:           {stats['min']:.2f}\n")
                f.write(f"  Max:           {stats['max']:.2f}\n")
                f.write(f"  Std Deviation: {stats['stdev']:.2f}\n")
                f.write(f"  Unique values: {stats['unique_count']}\n")
                f.write(f"  1st Quartile:  {stats['q1']:.2f}\n")
                f.write(f"  3rd Quartile:  {stats['q3']:.2f}\n\n")

        print(f"\nReport written to '{filename}'.")
    except Exception as e:
        print(f"Error writing report: {e}")


# -------------------- Menu & Main -------------------- #

def show_menu() -> str:
    """Display the menu and return the user's choice."""
    print("\n--- Product Data Analysis Menu ---")
    print("1. Show statistics for a numeric column")
    print("2. Show frequency table for any column")
    print("3. Write full statistics report to file")
    print("4. Exit")
    return input("Enter your choice (1-4): ").strip()


def main() -> None:
    """
    Main function:
    - Loads products100.csv
    - Cleans the data
    - Runs a menu loop until the user exits
    """
    print("Welcome to the Product Data Analyzer!")

    # If your file is named differently, change this line:
    filename = "products100.csv"
    print(f"Loading data from '{filename}'...")

    df = load_dataset(filename)
    if df.empty:
        print("No data loaded. Exiting.")
        return

    print("Cleaning data (filling missing values, dropping incomplete rows)...")
    df = clean_product_data(df)

    print("\nDataset loaded and cleaned successfully.")
    print("Available columns:")
    print(", ".join(df.columns))

    # Menu loop
    while True:
        choice = show_menu()

        if choice == "1":
            column = input("Enter the numeric column name (e.g., Price, Stock, Index): ").strip()
            stats = compute_numeric_stats(df, column)
            display_stats(column, stats)

        elif choice == "2":
            column = input("Enter the column name for a frequency table (e.g., Brand, Category, Color): ").strip()
            freq = get_frequency_table(df, column)
            display_frequency_table(column, freq)

        elif choice == "3":
            cols_input = input(
                "Enter numeric column names for the report, separated by commas (e.g., Price, Stock, Index): "
            )
            cols = [c.strip() for c in cols_input.split(",") if c.strip()]
            if not cols:
                print("No columns entered. Returning to menu.")
                continue

            out_file = input("Enter output filename (default: product_report.txt): ").strip()
            if out_file == "":
                out_file = "product_report.txt"

            write_report(df, cols, out_file)

        elif choice == "4":
            print("Exiting Product Data Analyzer. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 4.")


if __name__ == "__main__":
    main()
