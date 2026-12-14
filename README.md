# market-data-pipeline
Market Data Pipeline Project.

# market-data-pipeline

A learning project for building market data and trading tools in Python. It starts with pandas basics on sample trade data and will grow into a pipeline that fetches, cleans, stores and analyses market data.

## Setup

1. Clone the repo:
   ```bash
   git clone https://github.com/YKBANDZ/market-data-pipeline.git
   cd market-data-pipeline
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac/Linux
   .venv\Scripts\activate         # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Open the notebooks in VS Code (select the `.venv` kernel) or run:
   ```bash
   jupyter notebook
   ```

## Structure

```
market-data-pipeline/
├── notebooks/         # Jupyter notebooks for exercises and exploration
├── data/              # Local data files (raw and processed)
├── requirements.txt   # Python dependencies
└── README.md
```

## Progress

- [x] 01 – pandas basics: trades DataFrame, notional, filtering, groupby

Git Instructions
cd into the project folder.
Switch the venv on.
Run git pull, which only matters if you've worked from another machine.
Code.
Run git add → git commit -m "<what you did>" → git push.

## Projec Setup 


## Design note

### Data - Here is where you draw out the data table and include all the fields. First table is not actually our table but information on the same thuing. 

Daily prices for 5 major stocks (3 US, 2 UK) and 1 exchange rate.

| Ticker | Company / currency | Market | yfinance symbol |
|---|---|---|---|
| AAPL | Apple | US (NASDAQ) | `AAPL` |
| MSFT | Microsoft | US (NASDAQ) | `MSFT` |
| JPM | JPMorgan Chase | US (NYSE) | `JPM` |
| BARC.L | Barclays | UK (LSE) | `BARC.L` |
| HSBA.L | HSBC | UK (LSE) | `HSBA.L` |
| GBP/USD | British pound / US dollar | FX | `GBPUSD=X` |

**Fields (OHLCV + adjusted close)**, one row per ticker per trading day:
- **Open**: price at the first trade of the day
- **High / Low**: highest and lowest prices during the day
- **Close**: price at the last trade of the day
- **Adj close**: close adjusted for dividends and stock splits (used for return calculations)
- **Volume**: number of shares traded

**Date range:** 1 January 2020 to today
**Frequency:** daily (trading days only, so no weekends or market holidays)

### Source - List all your potential sources here with a quick expalination of why. List pros and cons 

**yfinance**, a free Python library that pulls data from Yahoo Finance.

- **Pros:** free, no API key, simple to use, covers US, UK and FX in one place.
- **Cons:** unofficial (not supported by Yahoo), so it can break without warning or rate-limit heavy use. Data quality is not guaranteed, which is why the pipeline includes a validation step.

Fine for learning; a production system would use a paid, supported feed.

### Storage - Do same thing as the source. 

**SQLite**, a single-file database at `data/market.db`.

- No server to install; built into Python (`sqlite3` module).
- Supports SQL queries, which is a step up from CSV files.
- The database file is excluded from Git (`data/*.db` in `.gitignore`), because it can be rebuilt by running the pipeline.

### Schema

Table: `prices`

| Column | Type | Notes |
|---|---|---|
| ticker | TEXT | yfinance symbol, e.g. `AAPL`, `BARC.L`, `GBPUSD=X` |
| date | TEXT | ISO format `YYYY-MM-DD` (SQLite has no native date type) |
| Close | float64 | |
| High | float64 | |
| Low | float64 | |
| Open | float64 | |
| volume | int64 | |
| adj_close | float64 | Nullable: not meaningful for FX |

**Primary key: (ticker, date).** Only one row can exist per ticker per day, so re-running the pipeline cannot create duplicates; the database rejects them.

```sql
CREATE TABLE IF NOT EXISTS prices (
    ticker    TEXT    NOT NULL,
    date      TEXT    NOT NULL,
    open      float64,
    high      float64,
    low       float64,
    close     float64,
    volume    int64,
    adj_close float64
    PRIMARY KEY (ticker, date)
);
```

### Pipeline

1. **Fetch:** download daily OHLCV data from yfinance for each ticker over the date range.
2. **Validate:** check the raw data before trusting it: no duplicate (ticker, date) rows, prices > 0, `high ≥ low`, `high ≥ open/close ≥ low`, no unexpected gaps. Validation *detects* problems but does not change anything.
3. **Clean:** *fix* what validation found: rename columns to match the schema, format dates as `YYYY-MM-DD`, drop or flag bad rows, set FX volume to NULL.
4. **Store:** write the clean data into the `prices` table. Rows that already exist are skipped or updated, never duplicated.
5. **Test:** automated tests (pytest) that check the pipeline end to end: re-running adds no duplicates, a known close for a known date matches, and all validation rules pass on stored data.

### Known issues / decisions

- **UK stocks are quoted in pence (GBp), not pounds.** BARC.L at 250 means £2.50. Prices are stored as quoted (pence); conversion happens at analysis time. A `currency` column may be added later.
- **FX has no real volume or adjusted close.** yfinance returns volume = 0 for GBP/USD; this is stored as NULL. Adj close equals close.
- **Different market calendars.** US and UK markets have different holidays, so tickers won't all have the same dates. This is expected, not a data gap.
- **Time zones.** Dates are the exchange's local trading date.
- **Auto_adjust.** to get adj_close you must add auto_adjust=false into arguemnt.


# Dummy CSV: What's broken: 

What's broken, and where
Problem	Where	What clean_prices should do
1-day gap	Wed 4 Nov is missing	Add the row and forward-fill it from 3 Nov
Junk text in a number column	5 Nov close is --	Convert to NaN (don't crash)
Spaces around a number	6 Nov open is 231.80	Should end up as 231.8
Commas in volume	6 Nov and 24 Nov (quoted, because the CSV itself uses commas)	Strip the commas → 39876300
Out of order	10 Nov comes before 9 Nov	Sort ascending
Duplicate date	11 Nov appears twice with different prices	Keep one (decide: first or last?)
Empty cell	12 Nov volume is blank	NaN
4-day gap	16–19 Nov missing (Mon–Thu)	Flag the gap; fill at most 16 Nov and leave 17–19 Nov as NaN