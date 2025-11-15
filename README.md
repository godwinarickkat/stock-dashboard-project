# 🚀 Stock Data Intelligence Dashboard

**Check out the live demo:** **[https://stock-dashboard.onrender.com](https://stock-dashboard.onrender.com)**



This project is a mini financial data platform...

# 🚀 Stock Data Intelligence Dashboard

This project is a mini financial data platform built for the Jarnox internship assignment. It includes a Python backend (FastAPI) that serves processed stock market data, and a modern, dark-mode frontend (HTML/JS/Chart.js) to visualize it.


## 🌟 Features

* **Backend API:** Built with **FastAPI**, providing high performance and automatic OpenAPI (Swagger) docs.
* **Data Collection:** Uses **yfinance** to fetch 3 years of historical stock data.
* **Data Processing:** Uses **Pandas** to clean data and calculate all required metrics:
    * Daily Return
    * 7-day Moving Average
    * 52-week High/Low
* **💡 Creative Metric:** **30-day Volatility**. This is the rolling standard deviation of daily returns, a common measure of risk.
* **Database:** Stores all processed data in a **SQLite** database (`stocks.db`).
* **Dynamic Frontend:** A responsive, dark-mode dashboard using **Chart.js** that:
    * Lists all available companies.
    * Displays key summary cards (52-week H/L, Avg. Close) with custom green/red colors.
    * Shows a line chart for closing prices and the 7-day moving average.
* **Bonus Comparison:** A second chart allows users to select and compare the 30-day closing prices of any two stocks.

## ⚙️ Tech Stack

* **Backend:** Python, FastAPI, Uvicorn
* **Data:** Pandas, yfinance, SQLAlchemy
* **Database:** SQLite
* **Frontend:** HTML, CSS, JavaScript (Fetch API)
* **Visualization:** Chart.js

## 🛠️ Setup & Run

### 1. Prerequisites

* Python 3.8+
* Git

### 2. Installation

1.  **Clone the repository:**
    ```bash
    git clone [YOUR_GITHUB_REPO_LINK]
    cd stock-dashboard-project
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # On macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    
    # On Windows
    .\venv\Scripts\activate
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

### 3. Run the Application

(Must be run in order)

**Step 1: Seed the Database (Run only once)**
This script fetches data from yfinance and creates the `stocks.db` file.
```bash
python seed_db.py