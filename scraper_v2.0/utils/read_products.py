import json
from pathlib import Path

import pandas as pd

INPUT_PATH = Path("./data/scrapping_sheet_6.xlsx")
OUTPUT_PATH = Path("./data/products.json")


def get_marketplace_link(group: pd.DataFrame, account: str) -> str | None:
    """Return the first link for a marketplace, if available."""
    links = group.loc[group["account"].eq(account), "Link"]

    if links.empty:
        return None

    return links.iloc[0]


def clean_value(value):
    """Convert pandas missing values to None."""
    return None if pd.isna(value) else value


def build_product(sku: str, group: pd.DataFrame) -> dict:
    """Transform one SKU group into the product structure."""
    first = group.iloc[0]

    return {
        "brand": clean_value(first["brand"]),
        "name": sku,
        "category_main": clean_value(first["Category Main"]),
        "sub_category": clean_value(first["Sub category"]),
        "category_special": clean_value(first["Category special"]),
        "skin_concern": clean_value(first["Skin concern"]),
        "skin_concern_2": clean_value(first["Skin concern 2"]) or "",
        "product_type": clean_value(first["Product type"]),
        "skin_type": clean_value(first["Skin type"]),
        "SKU_size": int(first["SKU_size"]),
        "country_of_origin": clean_value(first["Country of origin"]),
        "amazon_link": get_marketplace_link(group, "Amazon"),
        "noon_link": get_marketplace_link(group, "Noon"),
        "comp_intensity": clean_value(first["Comp intensity"]),
        "extra_categorization": clean_value(first["Extra categorization"]),
    }


def build_products(df: pd.DataFrame) -> dict:
    """Build a product dictionary keyed by SKU."""
    return {
        sku: build_product(sku, group)
        for sku, group in df.groupby("SKU_name_fixed", dropna=False)
    }


def save_json(data: dict, path: Path) -> None:
    """Save data as formatted UTF-8 JSON."""
    with path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False,
            default=str,
        )


def main():
    df = pd.read_excel(INPUT_PATH)

    products = build_products(df)

    print(f"Products created: {len(products)}")

    save_json(products, OUTPUT_PATH)

    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
