import sys
from pathlib import Path

import pandas as pd


def main():
    prices_file = Path("prices_clean.csv")
    data_file = Path("scrapping_sheet_6.xlsx")
    output_file = Path("prices_clean_full_data.csv")

    # Check if input files exist
    missing_files = []

    for file in [prices_file, data_file]:
        if not file.exists():
            missing_files.append(str(file))

    if missing_files:
        print("ERROR: The following required files are missing:")

        for file in missing_files:
            print(f"  - {file}")

        input("\nPress Enter to exit...")
        sys.exit(1)

    try:
        print("Reading prices_clean.csv...")
        df_prices = pd.read_csv(prices_file)

        print("Reading scrapping_sheet_6.xlsx...")
        df_data = pd.read_excel(data_file)

        # Drop unwanted columns
        cols_drop = ["brand", "account", "SKU_size", "Link"]
        df_data.drop(columns=cols_drop, inplace=True)

        # Keep only one row per SKU
        df_data_unique = df_data.drop_duplicates(subset="SKU_name_fixed", keep="first")

        # Left merge
        final_df = df_prices.merge(
            df_data_unique,
            how="left",
            left_on="product_id",
            right_on="SKU_name_fixed",
            validate="many_to_one",
        )

        # Save output
        final_df.to_csv(output_file, index=False)

        print("\nSUCCESS!")
        print(f"Output saved to: {output_file}")
        print(f"Input rows: {len(df_prices)}")
        print(f"Output rows: {len(final_df)}")

    except Exception as e:
        print(f"\nERROR: {e}")

    input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()
