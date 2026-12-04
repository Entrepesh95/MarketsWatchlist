# Markets Watchlist

A web app that tracks cryptocurrency prices. You add coins to a watchlist, see
their live prices, and view a chart of how a coin's price has changed over time.

I built this to practise **full-stack development** and to learn how to work with
an **external API** responsibly — including caching data so I don't overload the
API I'm pulling from. The code is organised using **object-oriented programming**
so each part of the app has a clear, separate job.

---

## What it does
- Add a coin to your watchlist (e.g. bitcoin, ethereum, solana)
- See each coin's **current price**, pulled live from a market-data API
- Remove a coin you no longer want to track
- Click **See Chart** to view a coin's **price history** as a line chart
- Prices are **cached**, so the app reuses a recent price instead of calling the API every time

---

## How it's built (and what each part means)

- **Python** – the main programming language.
- **Flask** – builds the web server (handles requests, serves the page).
- **SQLite** – a lightweight database that stores the watchlist and price history.
- **CoinGecko API** – a free external service I pull live crypto prices from.
- **requests** – the Python library used to call that external API.
- **HTML / CSS / JavaScript** – the dashboard you see and interact with in the browser.
- **Chart.js** – a library for drawing the price-history chart.
- **pytest** – for the automated tests.

### The design (object-oriented)

The logic is split into two classes, each with one responsibility:

- **`MarketDataClient`** – handles everything about talking to the external price API.
- **`WatchlistDB`** – handles everything about the database (saving, reading, caching).

The Flask routes then just *use* these two objects. This keeps the web code short
and readable, and means each piece can be understood, changed, and tested on its own.
This is called **separation of concerns**.

### Caching (why it matters)

External APIs limit how often you can call them. So instead of asking CoinGecko for
a price every single time, the app first checks the database: if it already has a
price that's less than 60 seconds old, it uses that. It only calls the API when the
saved price is stale. This keeps the app fast and respectful of the API's rate limits —
a real concern for any app that depends on live data.


---

## How to run it on your own computer

1. Download or clone this project and open a terminal in the project folder.
2. Create a *virtual environment* (a private space for this project's tools):
   - On **Windows**: `python -m venv .venv` then `source .venv/Scripts/activate`
   - On **Mac/Linux**: `python3 -m venv .venv` then `source .venv/bin/activate`
3. Install what it needs: `pip install -r requirements.txt`
4. Start the web app: `python app.py`
5. Open your browser at `http://localhost:5000`

*(There's also a `main.py` that runs the core logic from the command line, without the web interface.)*

---

## Testing and Experiments

With the help of Claude(AI) I wrote automated tests (using **pytest**) for the database logic — adding and
listing coins, preventing duplicates, saving and reading price history, and the
caching behaviour. Each test runs against its own temporary database, so the tests
never touch real data.

The main reason for this is for learning on how to test applications to prevent future bugs, how to write them and experiment on why it matters.

Run them with:

```
pytest
```

## Adding a Chart to the prices
With the help of Claude (AI) i wanted to add a chart to see the prices, so I managed to investigate and 
add the chart to the app using chart.js 

---
