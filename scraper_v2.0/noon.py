import re


class NoonProductParser:
    def __init__(self):
        pass

    def clean_price(self, price_element):
        """Convert price element to float."""
        if not price_element:
            return 0.0

        text = price_element.get_text(strip=True)

        clean_val = re.sub(r"[^\d.]", "", text)

        try:
            return float(clean_val)
        except (ValueError, TypeError):
            return 0.0

    def normalize_count(self, value):
        """Convert 1.5K+, 1500+ into integer."""

        if not value:
            return None

        value = value.replace(",", "").upper().replace("+", "")

        if "K" in value:
            return int(float(value.replace("K", "")) * 1000)

        if "M" in value:
            return int(float(value.replace("M", "")) * 1000000)

        try:
            return int(value)

        except ValueError:
            return None

    def extract_recently_sold(self, soup):

        element = soup.find("div", string=re.compile(r"sold recently", re.I))

        if not element:
            return None

        text = element.get_text(strip=True)

        match = re.search(r"([\d,.]+[KkMm]?\+?)", text)

        if match:
            return self.normalize_count(match.group(1))

        return None

    def extract_rank_and_category(self, soup):

        rank_element = soup.find("span", class_=re.compile(r"_rank"))

        category_element = soup.find("span", class_=re.compile(r"_category"))

        if rank_element and category_element:
            rank_text = rank_element.get_text(strip=True)
            category_text = category_element.get_text(strip=True)

            match = re.search(r"\d+", rank_text)

            rank = int(match.group()) if match else None

            category = re.sub(r"^in\s+", "", category_text, flags=re.I).strip()

            return rank, category

        return None, None

    def extract_seller(self, soup):

        seller = soup.find(class_=re.compile(r"soldby", re.IGNORECASE))

        if seller:
            return seller.get_text(strip=True)

        return "noon"

    def parse(self, soup):

        product = {
            "brand": None,
            "name": None,
            "seller": None,
            "price_now": 0.0,
            "price_was": 0.0,
            "rank": None,
            "category": None,
            "promo_exception": None,
            "recently_sold": None,
        }

        product_info = soup.find(class_=re.compile(r"coredetails", re.IGNORECASE))

        if not product_info:
            return product

        # Brand
        brand = product_info.find(class_=re.compile(r"brandstorelink", re.IGNORECASE))

        product["brand"] = brand.get_text(strip=True) if brand else None

        # Name
        name = product_info.find(class_=re.compile(r"title", re.IGNORECASE))

        product["name"] = name.get_text(strip=True) if name else None

        # Seller
        product["seller"] = self.extract_seller(soup)

        # Prices
        product["price_now"] = self.clean_price(
            product_info.find("div", {"data-qa": "div-price-now"})
        )

        product["price_was"] = self.clean_price(
            soup.find("div", {"data-qa": "div-price-was"})
        )

        # Rank
        (product["rank"], product["category"]) = self.extract_rank_and_category(soup)

        # Promo
        promo = soup.find("span", class_=re.compile(r"_pdpDiscountTextTitle"))

        product["promo_exception"] = promo.get_text(strip=True) if promo else None

        # Sold count
        product["recently_sold"] = self.extract_recently_sold(soup)

        return product
