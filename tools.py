from agents import function_tool
import requests

@function_tool
def get_crypto_price(coin: str = "BTC", currency: str = "USD") -> str:
    """
    Fetch crypto price from Binance in the desired currency.
    If currency is not supported by Binance (like PKR), it converts from USD using exchangerate.host.
    """

    try:
        # Step 1: Fetch crypto price in USDT (1 USDT ≈ 1 USD)
        symbol = f"{coin.upper()}USDT"
        binance_url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"

        crypto_response = requests.get(binance_url)
        if crypto_response.status_code != 200:
            return f"❌ Binance API Error: {crypto_response.text}"

        crypto_data = crypto_response.json()
        usd_price = float(crypto_data.get("price", 0))

        if usd_price == 0:
            return f"❌ Could not find price for {coin.upper()}."

        # Step 2: If USD or USDT requested → return directly
        if currency.upper() in ["USD", "USDT"]:
            return f"💰 {coin.upper()} current price is ${usd_price:,.2f} USD."

        # Step 3: Convert USD → Target currency using exchangerate.host
        fx_url = f"https://api.exchangerate.host/convert?from=USD&to={currency.upper()}"
        fx_response = requests.get(fx_url)

        if fx_response.status_code != 200:
            return f"❌ Conversion API Error: {fx_response.text}"

        fx_data = fx_response.json()
        rate = fx_data.get("result")

        if not rate:
            return f"❌ Could not find conversion rate for {currency.upper()}."

        converted_price = usd_price * rate
        return f"💰 {coin.upper()} current price in {currency.upper()} is {converted_price:,.2f}."

    except Exception as e:
        return f"❌ Error fetching crypto price: {e}"
