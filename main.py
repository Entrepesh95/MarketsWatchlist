import requests

def get_price(symbol):
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={symbol}&vs_currencies=usd"

    try:
        response = requests.get(url)
        data = response.json()
        return data[symbol]["usd"]
    except Exception as e:
        print("Error fetching price:", e)
        return None

print(get_price("bitcoin"))