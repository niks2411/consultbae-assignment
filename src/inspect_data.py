from pathlib import Path
import pandas as pd


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


FILES = {
    "Naukri Applicants": "source1_naukri_applicants.csv",
    "Gig Workers": "source2_gig_workers.csv",
    "CBNexus Contacts": "source3_cbnexus_contacts.csv",
}


def inspect_dataset(source_name, filename):
    filepath = DATA_DIR / filename

    print("\n" + "=" * 80)
    print(f"{source_name}")
    print(f"File: {filename}")
    print("=" * 80)

    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        print(f"ERROR reading file: {e}")
        return

    # Basic information
    print("\n--- BASIC INFORMATION ---")
    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"Columns: {list(df.columns)}")

    # Data types
    print("\n--- DATA TYPES ---")
    print(df.dtypes.to_string())

    # Missing values
    print("\n--- MISSING VALUES ---")
    missing = df.isnull().sum()

    if missing.sum() == 0:
        print("No missing values found.")
    else:
        print(missing[missing > 0].to_string())

    # Completely blank rows
    print("\n--- COMPLETELY BLANK ROWS ---")
    blank_rows = df.isna().all(axis=1)

    if blank_rows.sum() == 0:
        print("No completely blank rows found.")
    else:
        print(f"Found {blank_rows.sum()} completely blank row(s).")
        print(df[blank_rows].to_string())

    # Duplicate rows
    print("\n--- EXACT DUPLICATE ROWS ---")
    duplicates = df[df.duplicated(keep=False)]

    if duplicates.empty:
        print("No exact duplicate rows found.")
    else:
        print(f"Found {len(duplicates)} duplicate row(s).")
        print(duplicates.to_string(index=True))

    # Unique values for categorical columns
    print("\n--- UNIQUE VALUES ---")

    for column in df.columns:
        if df[column].dtype == "object":
            unique_values = df[column].dropna().unique()

            print(f"\n{column}:")
            print(f"Unique values: {len(unique_values)}")

            # Only print values if there aren't too many
            if len(unique_values) <= 30:
                print(list(unique_values))

    # First few rows
    print("\n--- FIRST 5 ROWS ---")
    print(df.head().to_string(index=False))

    # Last few rows
    print("\n--- LAST 5 ROWS ---")
    print(df.tail().to_string(index=False))


def main():
    print("\n")
    print("#" * 80)
    print("CONSULTBAE DATA INSPECTION")
    print("#" * 80)

    for source_name, filename in FILES.items():
        inspect_dataset(source_name, filename)

    print("\n" + "#" * 80)
    print("INSPECTION COMPLETE")
    print("#" * 80)


if __name__ == "__main__":
    main()
