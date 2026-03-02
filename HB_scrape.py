import argparse
import random
import re
import time
from urllib.parse import urlparse, urlunparse
import logging
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By


def base_url(url: str) -> str:
    p = urlparse(url)
    return urlunparse((p.scheme, p.netloc, p.path.rstrip("/") + "/", "", "", ""))


def paged_url(root: str, n: int) -> str:
    return root if n == 1 else f"{root}?page={n}#products-list"


def gbp_number(s: str):
    if not s:
        return None
    m = re.search(r"(\d+(?:\.\d+)?)", s.replace(",", ""))
    return float(m.group(1)) if m else None


def is_first_page_url(current: str, root: str) -> bool:
    c = current.split("#")[0].rstrip("/")
    r = root.split("#")[0].rstrip("/")
    if c == r:
        return True
    return ("?page=" not in c) or ("?page=1" in c)


def pick_price(card):
    fp = card.find_elements(By.CSS_SELECTOR, "")
    if fp and fp[0].text.strip():
        return fp[0].text.strip()
    p = card.find_elements(By.CSS_SELECTOR, "']")
    return p[0] if p and p[0].text.strip() else ""


def scrape(driver):
    out = []
    cards = driver.find_elements(By.CSS_SELECTOR, "")
    for card in cards:
        t = card.find_elements(By.CSS_SELECTOR, "")
        title = t[0] if t else ""

        m = card.find_elements(By.CSS_SELECTOR, "")
        rating_text = m[0].get_attribute("").strip() if m else ""

        price = gbp_number(pick_price(card))
        out.append((title, rating_text, price))
    return out


def next_page(n: int, reset: bool) -> int:
    k = n + 1
    return k - (n - 1) if reset else k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url", default="https://www.hollandandbarrett.com/shop/vitamins-supplements/vitamins-supplements-shop-all/", nargs="?")
    ap.add_argument("--iterations", type=int, default=25)
    args = ap.parse_args()

    root = base_url(args.url)

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--window-size=3840,2160")

    driver = webdriver.Chrome(options=opts)

    n = 1
    try:
        for _ in range(args.iterations):
            driver.get(paged_url(root, n))
            time.sleep(random.uniform(0.1, 5.0))

            rows = scrape(driver)
            for title, rating_text, price in rows:
                print(f"{title}\t{rating_text}\t{price}")

            reset = (n >= 2) and is_first_page_url(driver.current_url, root)
            n = next_page(n, reset)
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
