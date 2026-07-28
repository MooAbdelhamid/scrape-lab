import datetime
import json
import os
from pathlib import Path

import pandas as pd
from noon import NoonProductParser
from scraper import Scraper
from utils.utils import create_noon_row, load_keys, reset_keys_if_old

# Used Paths
PRICES_PATH = Path("data/prices_clean.csv")
KEY_PATH = Path("data/prices_key.csv")
ITEMS_PATH = Path("./data/products_links.json")

# Load Products File
with open(ITEMS_PATH, "r", encoding="utf-8") as f:
    PRODUCTS = json.load(f)

# Today's Date
today = datetime.date.today()

# Class Init
scraper = Scraper()
parser = NoonProductParser()

# Read Keys
keys = pd.read_csv(KEY_PATH)
keys["date"] = pd.to_datetime(keys["date"]).dt.date

# Check if today
keys = load_keys(KEY_PATH)
keys = reset_keys_if_old(keys=keys, key_path=KEY_PATH, today=today)


for product_id, product in PRODUCTS.items():
    key_exists = (
        (keys["product_id"] == product_id)
        & (keys["account"].str.lower() == "noon")
        & (keys["date"] == today)
    ).any()

    if key_exists:
        print(f"Skipping {product_id}: already scraped today")
        continue

    if product["noon_link"]:
        soup = scraper.get_html(product["noon_link"])
        info_noon = parser.parse(soup)

        row_noon = create_noon_row(
            product_id=product_id, product=product, info_noon=info_noon, today=today
        )

        print(row_noon)
        file_exists = os.path.isfile(PRICES_PATH)
        pd.DataFrame([row_noon]).to_csv(
            PRICES_PATH, mode="a", header=not file_exists, index=False, encoding="utf-8"
        )

        key_noon = pd.DataFrame(
            [{"product_id": product_id, "account": "noon", "date": today}]
        )

        file_exists = os.path.isfile(KEY_PATH)
        key_noon.to_csv(
            KEY_PATH, mode="a", header=not file_exists, index=False, encoding="utf-8"
        )

        keys = pd.concat([keys, key_noon], ignore_index=True)
        break
