import datetime
import json
import re
from pathlib import Path

import pandas as pd
from noon import NoonProductParser
from scraper import Scraper
from utils.utils import load_keys, reset_keys_if_old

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
    if product["noon_link"]:
        soup = scraper.get_html(product["noon_link"])

        product_info = soup.find(class_=re.compile(r"coredetails", re.IGNORECASE))
        name = product_info.find(class_=re.compile(r"title", re.IGNORECASE))
        print(name.get_text())

        break
