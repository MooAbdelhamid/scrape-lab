from pathlib import Path
from typing import Any

import pandas as pd

KEY_COLUMNS = [
    "product_id",
    "account",
    "date",
]


def create_noon_row(
    product_id: str, product: dict[str, Any], info_noon: dict[str, Any], today
) -> dict[str, Any]:
    """Create a cleaned price row from parsed Noon product data."""

    price_now = info_noon["price_now"]
    price_was = info_noon["price_was"]
    size_ml = product["SKU_size"]

    promo_percentage = (price_now / price_was) - 1 if price_was > 0 else 0

    return {
        "product_id": product_id,
        "date": today,
        "brand": info_noon["brand"],
        "price_now": price_now,
        "price_was": price_was,
        "account": "Noon",
        "promo_percentage": promo_percentage,
        "promo_exception": info_noon["promo_exception"],
        "size_ml": size_ml,
        "price_ml_now": price_now / size_ml,
        "price_ml_was": price_was / size_ml,
        "rank": info_noon["rank"],
        "category": info_noon["category"],
        "seller": info_noon["seller"],
        "link": product["noon_link"],
        "sold_recently": info_noon["recently_sold"],
    }


def load_keys(key_path: Path) -> pd.DataFrame:
    """Load the scraping keys and convert dates to date objects."""

    keys = pd.read_csv(key_path)

    keys["date"] = pd.to_datetime(keys["date"]).dt.date

    return keys


def reset_keys_if_old(keys: pd.DataFrame, key_path: Path, today) -> pd.DataFrame:
    """Clear the key file if it contains keys from a previous date."""

    if keys["date"].ne(today).any():
        print("Old keys found. Clearing files...")

        empty_keys = pd.DataFrame(columns=KEY_COLUMNS)

        empty_keys.to_csv(key_path, index=False)

        keys = load_keys(key_path)

    return keys
