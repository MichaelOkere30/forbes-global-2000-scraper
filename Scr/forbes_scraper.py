"""
Forbes Global 2000 Scraper
Scrapes the full Forbes Global 2000 list using Selenium + BeautifulSoup
and exports the results to a CSV file.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from bs4 import BeautifulSoup
import time
import pandas as pd


# ── Constants ────────────────────────────────────────────────────────────────

URL = "https://www.forbes.com/lists/global2000/"
OUTPUT_FILE = "Forbes_Global_2000_ranks.csv"
NUM_COLUMNS = 8
PAGE_LOAD_WAIT = 3       # seconds to wait after initial page load
PAGINATION_WAIT = 2      # seconds to wait after clicking Next
NEXT_BUTTON_TIMEOUT = 10 # max seconds for WebDriverWait on page change


# ── Scraping ─────────────────────────────────────────────────────────────────

def get_headers(table):
    """Extract column headers from the table."""
    columns = table.find_all("span", class_="header-content-text")
    return [col.text.strip() for col in columns]


def get_page_rows(table):
    """Extract all data rows from the current page's table."""
    rows = []
    for row in table.find_all("div", class_="table-row-group"):
        cells = row.find_all("div", class_="table-cell")
        if cells:
            rows.append([cell.text.strip() for cell in cells])
    return rows


def is_next_button_disabled(button):
    """Check whether the Next pagination button is disabled."""
    return (
        "disabled" in (button.get_attribute("class") or "") or
        button.get_attribute("disabled") is not None or
        button.get_attribute("aria-disabled") == "true"
    )


def scrape_forbes() -> tuple[list, list]:
    """
    Drive the browser through all pages of the Forbes Global 2000 list,
    returning (headers, all_rows).
    """
    browser = webdriver.Firefox()
    browser.get(URL)
    time.sleep(PAGE_LOAD_WAIT)

    all_rows = []
    headers = None
    previous_first_cell = None

    try:
        while True:
            soup = BeautifulSoup(browser.page_source, "html.parser")
            table = soup.find("div", class_="table-wrapper")

            if headers is None:
                headers = get_headers(table)

            page_rows = get_page_rows(table)
            all_rows.extend(page_rows)
            print(f"Scraped {len(page_rows)} rows | Total so far: {len(all_rows)}")

            if page_rows and page_rows[0]:
                previous_first_cell = page_rows[0][0]

            try:
                next_button = browser.find_element(
                    By.CSS_SELECTOR, "button[aria-label='Next']"
                )

                if is_next_button_disabled(next_button):
                    print("Reached the last page. Stopping scraper.")
                    break

                browser.execute_script("arguments[0].click();", next_button)

                # Wait until the first cell's text changes (page has turned)
                WebDriverWait(browser, NEXT_BUTTON_TIMEOUT).until(
                    lambda d: d.find_element(
                        By.XPATH,
                        "//div[contains(@class,'table-wrapper')]"
                        "//div[contains(@class,'table-cell')][1]"
                    ).text != previous_first_cell
                )

                time.sleep(PAGINATION_WAIT)

            except Exception as e:
                print(f"Pagination stopped. Reason: {e}")
                break

    finally:
        browser.quit()

    return headers, all_rows


# ── Data Processing ───────────────────────────────────────────────────────────

def build_dataframe(headers: list, all_rows: list) -> pd.DataFrame:
    """Flatten the nested row list and restructure into a DataFrame."""
    flat_cells = []
    for row in all_rows:
        if isinstance(row, list):
            flat_cells.extend(row)
        else:
            flat_cells.append(row)

    structured = [
        flat_cells[i : i + NUM_COLUMNS]
        for i in range(0, len(flat_cells), NUM_COLUMNS)
    ]

    print(f"Total structured rows: {len(structured)}")
    return pd.DataFrame(structured, columns=headers)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Starting Forbes Global 2000 scraper...")
    headers, all_rows = scrape_forbes()

    df = build_dataframe(headers, all_rows)
    print(df.head())
    print()
    df.info()

    df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nData saved to '{OUTPUT_FILE}'")


if __name__ == "__main__":
    main()
