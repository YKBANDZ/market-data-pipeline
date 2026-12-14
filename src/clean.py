""" Cleaning step of the market-data-pipeline"""

import numpy as np
import pandas as  pd
import logging

logger = logging.getLogger(__name__)

# Set your columns for table

PRICE_COLS = ["open","high","low","close","adj_close"]
NUMERIC_COLS = PRICE_COLS + ["volume"]
GAP_TRESHOLD = 3 # flags gaps of more than 3 business days 

# define your function 
def clean_prices(df: pd.DataFrame, ticker: str = "unknown") -> pd.DataFrame:
    """
    Clean daily OHLCV price data for single ticker. 

    Steps: 
        1. Parse the 'data' column and set it is as a DatatimeIndex
        2. Drop duplicate dates, keep the last row (assumed to be a correction.)
        3. Enforce numeric types: Values that are unparseable (e.g. "--") become NaN.
        4. Flags gaps of more than GAP_THRESHOLD missing business days (gap_flag = True on the first row after the gap)
        5. Reindex to every business  and forward fill at most one missing day. Only rows that were missing are filled. NaNs in the rows are left as NaN

    Assumptions: 
        - One ticker only (duplicate dates are errors, not other tickers)
        -Business day calender (Mon-Fri). Bank holidays are not known, so they count as missing days 

    Returns:
        A new dataframe; the input is not modified 

    """

    df = df.copy()
    logger.debug("%s: cleaning %d input rows", ticker, len(df))

    # 1. Dates - text - datetime - index - then sort
    df.columns = df.columns.str.strip().str.lower()
    df["date"] = pd.to_datetime(df["date"].astype(str).str.strip())
    df = df.set_index("date").sort_index()


    #2 Duplicate dates: Keep the last occurence
    before = len(df)
    df = df[~df.index.duplicated(keep="last")]
    dropped = before - len(df)
    if dropped:
        logger.warning("%s: dropped %d duplicate dates(s), kept last", ticker, dropped)

    #3 Numeric types: strip spaces and thousands separators, junk -> NaN
    for col in NUMERIC_COLS:
        was_missed = df[col].isna()
        cleaned = df[col].astype(str).str.strip().str.replace(",","", regex= False)
        df[col] = pd.to_numeric(cleaned, errors="coerce")
        coerced = (df[col].isna() & ~was_missed.sum())
        if coerced:
            logger.warning("%s: %d unparseable value(s) in '%s' set to NaN", ticker, coerced, col)
    
    # 4 flag big gaps (measured before filling, while gaps are still visible)
    dates= df.index.values.astype("datetime64[D]")
    missing = np.zeros(len(df), dtype=int)
    missing[1:] = np.busday_count(dates[:-1], dates[1:]) - 1 
    df["gap_flag"] = missing > GAP_TRESHOLD
    for date, n in zip(df.index[df["gap_flag"]], missing[df["gap_flag"]]):
        logger.warning("%s: gap of %d business dyas before %s", ticker, n , date.date())

    # 5. Add rows for missing busines days, fill at most one 
    orginal_dates = df.index
    full_range = pd.bdate_range(df.index.min(), df.index.max(), name="date")
    df = df.reindex(full_range)

    new_rows = ~df.index.isin(orginal_dates)
    filled = df[NUMERIC_COLS].ffill(limit=1)
    df.loc[new_rows, NUMERIC_COLS] = filled.loc[new_rows]

    n_filled = int(new_rows.sum() - df.loc[new_rows, "close"].isna().sum())
    n_unfilled = int(df.loc[new_rows, "close"].isna().sum())
    logger.info("%s: forward filled %d, missing day(s)", ticker, n_filled)
    if n_unfilled:
        logger.info("%s: %d missing day(s) left as NaN (gap too long to fill)", ticker, n_unfilled)

    df["gap_flag"] = df["gap_flag"].fillna(False).astype(bool)

    logger.info("%s: cleaned %d rows (%s to %s)", ticker, len(df), df.index.min(), df.index.max())

    return df
