from pathlib import Path
import pandas as pd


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
    print(source_name)
    print("=" * 80)

    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        print(f"ERROR: {e}")
        return

    print(f"\nRows: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"Column names: {list(df.columns)}")

    print("\n--- DATA TYPES ---")
    print(df.dtypes.to_string())

    print("\n--- MISSING VALUES ---")
    missing = df.isnull().sum()

    if missing.sum() == 0:
        print("No missing values.")
    else:
        print(missing[missing > 0].to_string())

    print("\n--- COMPLETELY BLANK ROWS ---")
    blank_rows = df.isna().all(axis=1)

    if blank_rows.sum() == 0:
        print("None")
    else:
        print(f"Found {blank_rows.sum()} blank row(s)")
        print(df[blank_rows].to_string())

    print("\n--- EXACT DUPLICATE ROWS ---")
    duplicates = df[df.duplicated(keep=False)]

    if duplicates.empty:
        print("None")
    else:
        print(duplicates.to_string(index=True))

    print("\n--- UNIQUE VALUES ---")

    for column in df.columns:
        if df[column].dtype == "object":
            values = df[column].dropna().unique()

            print(f"\n{column}: {len(values)} unique values")

            if len(values) <= 30:
                print(list(values))

    print("\n--- FIRST 5 ROWS ---")
    print(df.head().to_string(index=False))


def main():
    print("\n" + "#" * 80)
    print("CONSULTBAE DATA INSPECTION")
    print("#" * 80)

    for source_name, filename in FILES.items():
        inspect_dataset(source_name, filename)

    print("\n" + "#" * 80)
    print("INSPECTION COMPLETE")
    print("#" * 80)


if __name__ == "__main__":
    main()
