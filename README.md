# Forbes Global 2000 Web Scraper

## Project Overview

A dynamic web scraper that extracts the complete **Forbes Global 2000** list — the annual ranking of the world's largest public companies — using a hybrid Selenium + BeautifulSoup approach. The scraper navigates a JavaScript-rendered, paginated table across 20 pages to collect all 2,000 company records and exports the clean dataset to CSV.

---

## Problem Statement

The Forbes Global 2000 list is rendered client-side via JavaScript, meaning the full table data is not available in the static HTML. A traditional `requests` + BeautifulSoup scraper would fail because the page must be fully executed in a real browser before the data appears. This project solves that by combining:

- **Selenium** to drive a real browser and handle JavaScript rendering and pagination
- **BeautifulSoup** for fast, readable HTML parsing once the page is loaded

---

## Tech Stack

| Tool | Purpose |
|---|---|
| `selenium` | Browser automation & JavaScript rendering |
| `beautifulsoup4` | HTML parsing & data extraction |
| `pandas` | Data structuring & CSV export |
| `Firefox / GeckoDriver` | Headless browser engine |

---

## How It Works

### 1. Browser Automation
Selenium launches a Firefox instance and navigates to the Forbes Global 2000 URL, waiting for the initial JavaScript render.

### 2. Page-by-Page Scraping Loop
A `while True` loop runs until the "Next" button is disabled (last page reached):
- Grabs the live `page_source` from the browser
- Passes it to BeautifulSoup for parsing
- Extracts all rows from `div.table-row-group` elements
- Appends collected rows to a master list

### 3. Pagination Handling
The next page button is located via CSS selector (`button[aria-label='Next']`) and clicked using JavaScript (`execute_script`). A `WebDriverWait` waits until the first table cell changes content, confirming the new page has loaded, before the next iteration begins.

### 4. Termination Condition
The loop checks three button attributes (`class`, `disabled`, `aria-disabled`) to detect when the last page is reached.

### 5. Data Structuring
Scraped rows (40 per page × 20 pages = 800 rows, flattened and restructured into 2,000 records × 8 columns) are loaded into a `pandas` DataFrame and exported to CSV.

---

## Dataset

**2,000 company records** across 8 columns:

| Column | Description |
|---|---|
| `RANK` | Forbes Global 2000 ranking |
| `NAME` | Company name |
| `HEADQUARTERS` | Country of headquarters |
| `INDUSTRY` | Industry sector |
| `SALES` | Annual revenue |
| `PROFIT` | Annual profit |
| `ASSETS` | Total assets |
| `MARKET VALUE` | Market capitalisation |

**Sample records:**

| RANK | NAME | HEADQUARTERS | INDUSTRY | SALES |
|------|------------------|---------------|----------------------|-----------|
| 1 | JPMorgan Chase | United States | Banking | \$285.11B |
| 2 | Berkshire Hathaway | United States | Insurance | \$371.43B |
| 3 | ICBC | China | Banking | \$221.96B |
| 4 | Saudi Aramco | Saudi Arabia | Oil & Gas Operations | \$480.15B |
| 5 | Amazon | United States | Retail and Wholesale | $637.96B |
---

## Key Design Decisions

- **Hybrid Selenium + BS4**: Selenium handles the dynamic rendering; BeautifulSoup handles the fast, Pythonic parsing — keeping the scraping logic clean and readable.
- **JavaScript click over `.click()`**: Direct `.click()` calls on dynamically loaded elements can be intercepted by overlays; `execute_script` bypasses this reliably.
- **Content-change wait strategy**: Rather than a fixed `time.sleep()` for pagination, `WebDriverWait` monitors the first cell's text for a change, making the scraper faster and more robust against variable load times.
- **Triple disabled-state check**: Checking `class`, `disabled`, and `aria-disabled` ensures the end-of-list condition is caught regardless of how Forbes marks the button as inactive.

---

## Output

```
Forbes_Global_2000_ranks.csv
```
- 2,000 rows × 8 columns
- All values as strings (monetary figures include units, e.g. `$285.11B`, `$59.36B`)

---

## Potential Extensions

- Parse monetary string values (e.g. `$285.11B`) into numeric floats for quantitative analysis
- Add country/region grouping and industry breakdown visualisations
- Schedule annual re-runs to track year-over-year ranking changes
- Enrich with additional data sources (e.g. founding year, employee count)
