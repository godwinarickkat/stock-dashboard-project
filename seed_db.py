import yfinance as yf
import pandas as pd
from sqlalchemy import create_engine
import os

# --- Configuration ---
# We will use a few tickers from different sectors
TICKERS = ['AAPL', 'MSFT', 'GOOGL', 'TCS.NS', 'INFY.NS', 'AMZN']
DB_FILE = 'stocks.db'
TABLE_NAME = 'stock_data'

def fetch_data(tickers):
    """Fetches 2 years of daily data for a list of tickers."""
    print(f"Fetching data for: {', '.join(tickers)}...")
    # Download 3 years of data to ensure we have enough for 52-week (252-day) calculations
    data = yf.download(tickers, period="3y", interval="1d")
    print("Data fetch complete.")
    return data

def process_data(data):
    """Cleans and transforms the multi-index DataFrame from yfinance."""
    print("Processing data...")
    # Stack the data to turn multi-level columns (e.g., ('Open', 'AAPL'))
    # into a single 'symbol' column.
    df_stacked = data.stack(future_stack=True).reset_index()
    df_stacked = df_stacked.rename(columns={'Ticker': 'symbol', 'Date': 'date'})

    # Ensure date is in the correct format
    df_stacked['date'] = pd.to_datetime(df_stacked['date'])
    
    # Drop rows with NaN in critical columns (e.g., non-trading days)
    df_stacked.dropna(subset=['Open', 'High', 'Low', 'Close'], inplace=True)
    
    # Ensure column names are clean and lower-case
    df_stacked.columns = df_stacked.columns.str.lower()
    
    # Sort by symbol and date to ensure correct rolling calculations
    df_stacked.sort_values(by=['symbol', 'date'], inplace=True)
    
    return df_stacked

def add_metrics(df_group):
    """Calculates all required metrics for a single stock group."""
    
    # 1. Daily Return = (CLOSE - OPEN) / OPEN
    df_group['daily_return'] = (df_group['close'] - df_group['open']) / df_group['open']
    
    # 2. 7-day Moving Average (on 'close' price)
    df_group['7_day_ma'] = df_group['close'].rolling(window=7).mean()
    
    # 3. 52-week (252 trading days) High/Low
    rolling_window = 252
    df_group['52_week_high'] = df_group['high'].rolling(window=rolling_window).max()
    df_group['52_week_low'] = df_group['low'].rolling(window=rolling_window).min()
    
    # 4. 💡 Creative Metric: 30-day Volatility
    # This is the rolling standard deviation of daily returns.
    # It's a common measure of risk.
    df_group['volatility_30d'] = df_group['daily_return'].rolling(window=30).std()
    
    return df_group

def save_to_db(df, db_file, table_name):
    """Saves the final DataFrame to a SQLite database."""
    print(f"Saving data to {db_file}...")
    # Delete the database file if it already exists to start fresh
    if os.path.exists(db_file):
        os.remove(db_file)
        print(f"Removed old {db_file}.")
        
    engine = create_engine(f"sqlite:///{db_file}")
    
    # Save the data to the SQL table
    # We use 'if_exists='replace'' to ensure a clean table every time
    df.to_sql(table_name, engine, if_exists='replace', index=False)
    
    print("Database seeding complete!")
    print(f"Total rows processed: {len(df)}")
    print(f"Companies added: {df['symbol'].unique().tolist()}")

def main():
    raw_data = fetch_data(TICKERS)
    
    if raw_data.empty:
        print("No data fetched. Check your internet connection or tickers.")
        return

    processed_df = process_data(raw_data)
    
    # Apply calculations per group (per symbol)
    # Using .groupby().apply() ensures rolling calculations are done per-symbol
    # and don't cross over between stocks.
    final_df = processed_df.groupby('symbol').apply(add_metrics)
    
    # Clean up and reset index
    final_df = final_df.reset_index(drop=True)
    
    # After rolling calculations, the first N rows will have NaNs.
    # We will forward-fill the first 252 days for 52-week H/L
    # and drop any remaining NaNs (e.g., from volatility).
    final_df = final_df.groupby('symbol').apply(lambda group: group.ffill().bfill())
    final_df.dropna(inplace=True)
    
    save_to_db(final_df, DB_FILE, TABLE_NAME)

if __name__ == "__main__":
    main()