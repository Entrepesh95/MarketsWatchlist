from flask import Flask, jsonify, request, render_template

from main import MarketDataClient, WatchlistDB

app = Flask(__name__)
client = MarketDataClient()
db = WatchlistDB()

#a function to provide the mainpage
@app.route("/")
def home():
    return render_template("index.html")

# this function will get the watchlist
@app.route("/api/watchlist", methods=["GET"])
def get_watchlist():
    result = []
    for coin in db.get_watchlist():
        symbol = coin["symbol"]
        price = db.get_recent_price(symbol)
        if price is None:
            price = client.get_price(symbol)
            if price is not None:
                db.save_price(symbol, price)
        result.append({"symbol": symbol, "price": price})
    return jsonify(result)

#a function to add a symbol and store in the db
@app.route("/api/watchlist", methods=["POST"])
def add_symbol():
    data = request.get_json()
    db.add_symbol(data["symbol"])
    return jsonify({"message": "symbol added"}), 201

#a function to remove the symbol from the db
@app.route("/api/watchlist/<symbol>", methods=["DELETE"])
def remove_symbol(symbol):
    db.remove_symbol(symbol)
    return jsonify({"message": "symbol removed"})

# a function to return the history of the price (which it fetches the chart)
@app.route("/api/history/<symbol>", methods=["GET"])
def history(symbol):
    return jsonify(db.get_price_history(symbol))

if __name__ == "__main__":
    app.run(debug=True, port=5000)