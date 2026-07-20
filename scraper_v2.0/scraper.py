import time

from bs4 import BeautifulSoup as bs
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


class Scraper:
    """
    Class that gets the html of a website using selenium

    Features:
    - Avoids bot detection
    - Can be dockerized & works on cloud
    """

    def __init__(self, headless=True):
        self.headless = headless

        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"

    def _create_driver(self):
        options = Options()

        if self.headless:
            options.add_argument("--headless=new")

        options.add_argument("--window-size=1280,1000")
        options.add_argument("--disable-gpu")

        options.add_argument(f"user-agent={self.user_agent}")

        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

        # Avoid automation flags
        options.add_argument("--disable-blink-features=AutomationControlled")

        driver = webdriver.Chrome(options=options)

        # Hide webdriver property
        driver.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": """
                    Object.defineProperty(
                        navigator,
                        'webdriver',
                        {
                            get: () => undefined
                        }
                    )
                """
            },
        )

        return driver

    def get_html(self, url, wait_time=5):
        driver = self._create_driver()

        try:
            print("Browser launched!")

            driver.get(url)

            # Wait for JavaScript rendering
            time.sleep(wait_time)

            print("Page title:", driver.title)

            html = driver.page_source

            return bs(html, "lxml")

        finally:
            driver.quit()
