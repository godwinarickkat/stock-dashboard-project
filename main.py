import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, text
from fastapi.middleware.cors import CORSMiddleware
import os
from pathlib import Path

# --- Database Setup ---
DB_FILE = 'stocks.db'
TABLE_NAME = 'stock_data'
# Get the absolute path to the database file
BASE_DIR = Path(__file__).resolve().parent
db_path = BASE_DIR / DB_FILE
engine = create_engine(f"sqlite:///{db_path}")

# Initialize FastAPI app
app = FastAPI(
    title="Stock Data Intelligence API",
    description="An API for fetching and analyzing stock market data. Built for the Jarnox internship assignment.",
    version="1.0.0"
)

# --- CORS Middleware ---
# This allows your frontend (running on a different port/domain) to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# --- API Endpoints ---

@app.get("/api/companies")
def get_companies():
    """
    Returns a list of all available company symbols.
    """
    try:
        query = f"SELECT DISTINCT symbol FROM {TABLE_NAME} ORDER BY symbol"
        with engine.connect() as conn:
            result = conn.execute(text(query)).fetchall()
        symbols = [row[0] for row in result]
        return {"companies": symbols}
    except Exception as e:
        print(f"!!! DEBUG: ERROR IN GET_COMPANIES: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/api/data/{symbol}")
def get_stock_data(symbol: str, days: int = 30):
    """
    Returns the last N days of stock data for a given symbol.
    Defaults to 30 days.
    """
    symbol = symbol.upper()
    query = f"""
        SELECT * FROM {TABLE_NAME}
        WHERE symbol = ?
        ORDER BY date DESC
        LIMIT ?
    """
    try:
        # Use parameters in read_sql to prevent SQL injection
        df = pd.read_sql(query, engine, params=(symbol, days), parse_dates=['date'])
        
        if df.empty:
            raise HTTPException(status_code=404, detail="Symbol not found or no data available")
            
        # Reverse the order to have the oldest date first (good for charts)
        df = df.sort_values(by='date', ascending=True)
        return df.to_dict('records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/api/summary/{symbol}")
def get_stock_summary(symbol: str):
    """
    Returns the 52-week high, 52-week low, and 52-week average close
    from the *most recent* data point available.
    """
    symbol = symbol.upper()
    # Get the single most recent row for the 52-week data
    query_summary = f"""
        SELECT 
            "52_week_high",
            "52_week_low",
            date
        FROM {TABLE_NAME}
        WHERE symbol = :symbol  
        ORDER BY date DESC
        LIMIT 1
    """
    
    # Calculate 52-week average close (avg of last 252 days)
    query_avg = f"""
        SELECT AVG(close) as avg_close
        FROM (
            SELECT close FROM {TABLE_NAME}
            WHERE symbol = :symbol  
            ORDER BY date DESC
            LIMIT 252
        )
    """
    try:
        # Define the parameter as a dictionary
        param_dict = {"symbol": symbol}
        
        with engine.connect() as conn:
            # Pass the dictionary as the parameter
            res_summary = conn.execute(text(query_summary), param_dict).fetchone()
            res_avg = conn.execute(text(query_avg), param_dict).fetchone()

        if not res_summary:
            raise HTTPException(status_code=404, detail="Symbol not found or no summary data")

        summary = {
            "52_week_high": res_summary[0],
            "52_week_low": res_summary[1],
            "date": res_summary[2],
            "52_week_avg_close": res_avg[0]
        }
        
        return summary
    except Exception as e:
        print(f"!!! DEBUG: ERROR IN GET_SUMMARY: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/api/compare")
def compare_stocks(symbol1: str = Query(..., description="First stock symbol"), 
                   symbol2: str = Query(..., description="Second stock symbol")):
    """
    (Bonus) Compares the last 30 days of closing prices for two stocks.
    """
    symbol1 = symbol1.upper()
    symbol2 = symbol2.upper()

    query = f"""
        SELECT date, symbol, close FROM {TABLE_NAME}
        WHERE symbol IN (?, ?)
        AND date IN (
            -- Get the most recent 30 trading days for symbol1
            SELECT date FROM {TABLE_NAME}
            WHERE symbol = ?
            ORDER BY date DESC
            LIMIT 30
        )
        ORDER BY symbol, date
    """
    try:
        df = pd.read_sql(query, engine, params=(symbol1, symbol2, symbol1), parse_dates=['date'])
        
        if df.empty:
            raise HTTPException(status_code=404, detail="One or both symbols not. found")

        # Pivot the data to have dates as index and symbols as columns
        df_pivot = df.pivot(index='date', columns='symbol', values='close')
        
        # Forward-fill missing values if one stock didn't trade on a day
        df_pivot = df_pivot.ffill().bfill()
        
        # Reset index to include date in the final JSON
        df_pivot = df_pivot.reset_index()

        return df_pivot.to_dict('records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error or processing error: {str(e)}")


# --- Mount Static Files (Frontend) ---
# This serves your index.html and script.js from the 'static' folder
# It must be *after* all your /api routes
app.mount("/", StaticFiles(directory="static", html=True), name="static")

# This is for running the app directly with `python main.py` (optional)
if __name__ == "__main__":
    import uvicorn
    print("Starting server... Access the dashboard at http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)