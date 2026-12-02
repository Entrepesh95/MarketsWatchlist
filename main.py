import requests
import sqlite3
from datetime import datetime

# a class to make connections, requests to the external API 
class MarketDataClient:

    def __init__(self):
        self.base_url = "https://api.coingecko.com/api/v3/simple/price"


    #a function to get data from the coinGecko server
    def get_price(self, symbol):

        url = f"{self.base_url}?ids={symbol}&vs_currencies=usd"

        # try/exc made if the API doesnt work, so the app doesnt crash
        try:
            #making the request
            response = requests.get(url)

            #turning JSON into a dict
            data = response.json()

            return data[symbol]["usd"]
        except Exception as e:
            print("Error fetching price:", e)
            return None



#a class that allows to create and store the prices
class WatchlistDB:

    # constructors
    def __init__(self, db_name="watchlist.db"):
        self.db_name = db_name
        self.create_tables()

    #this functions helps to open a connection to the db
    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row # this return a row["symbol"] instead of calling the rows like row[1], row[2]
        return conn

    # a function to create the tables if they dont exist
    def create_tables(self):
        conn = self.get_connection()
        cursor = conn.cursor()

        #creates the price table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS watchlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT UNIQUE NOT NULL
            )
        """)
        #creates the watchlist table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                price REAL NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    # a function to save the coin prices with the time
    def save_price(self, symbol, price):
        conn = self.get_connection()
        cursor = conn.cursor()
        timestamp = datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO prices (symbol, price, timestamp) VALUES (?, ?, ?)", (symbol, price, timestamp)
        )
        conn.commit()
        conn.close()

    # a function that reads the prices stored in the db
    def get_price_history(self, symbol):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM prices WHERE symbol = ? ORDER BY timestamp", (symbol,)
        )

        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    # a function that will help to add a symbol to the watchlist
    def add_symbol(self, symbol):
        conn = self.get_connection()
        cursor = conn.cursor()
        # avoiding duplicates in the watchlist
        try:
            cursor.execute("INSERT INTO watchlist (symbol) VALUES (?)", (symbol,))
            conn.commit()
        except sqlite3.IntegrityError:
            print(f"{symbol} is already in the watchlist")
        conn.close()

    # a function to remove the symbol from the watchlist
    def remove_symbol(self, symbol):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM watchlist WHERE symbol = ?", (symbol,))
        conn.commit()
        conn.close()

    #a function to return all the symbols from the watchlist
    def get_watchlist(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM watchlist")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    #this function is in charge of checking if the price is fresh or needs to fetch a new price
    def get_recent_price(self, symbol, max_age_seconds=10):
        conn = self.get_connection()
        cursor = conn.cursor()
        #query to grab the first row
        cursor.execute("SELECT * FROM prices WHERE symbol = ? ORDER BY timestamp DESC LIMIT 1", (symbol,))

        #fetching a single row
        row = cursor.fetchone()
        conn.close()


        if row is None:
            return None

        #calculating time to see if the last price is too old avoiding to burn out the API
        saved_time = datetime.fromisoformat(row["timestamp"])
        age = datetime.now() - saved_time

        if age.total_seconds() < max_age_seconds:
            return row["price"]
        return None

if __name__ == "__main__":
    client = MarketDataClient()
    db = WatchlistDB()



    # price = client.get_price("bitcoin")
    # db.save_price("bitcoin", price)

    # history = db.get_price_history("bitcoin")
    # for row in history:
    #     print(row["timestamp"], "-", row["symbol"], "-", row["price"])

    db.add_symbol("bitcoin")
    db.add_symbol("ethereum")

    for coin in db.get_watchlist():
        symbol = coin["symbol"]

        price = client.get_recent_price(symbol)
        if price in None:
            price = client.get_price(symbol)
            db.save_price(symbol, price)
            print(f"{symbol}: {price}")
        else:
            print(f"{symbol}: {price}")
