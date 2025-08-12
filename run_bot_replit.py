import os
import requests
from telegram import Bot
from datetime import datetime, timezone
import time

# ==== TELEGRAM KONFIGURATION ====
BOT_TOKEN = "8430745894:AAFYR_vf9M9EhT8WZxd4Sixh0gZ3x7-Z_q0"
CHAT_ID = "7802914682"

# ==== API KEYS ====
TWELVEDATA_API_KEY = "e6c5030b05ee423184065abb5495cd0f"
FINNHUB_API_KEY = "d2dq2thr01qjrul4ho0gd2dq2thr01qjrul4ho10"

bot = Bot(token=BOT_TOKEN)

# ==== GOLD-PREIS LADEN ===
def get_gold_price():
    url = f"https://api.twelvedata.com/time_series?symbol=XAU/USD&interval=15min&apikey={TWELVEDATA_API_KEY}&outputsize=1"
    r = requests.get(url)
    data = r.json()
    if "values" in data:
        return float(data["values"][0]["close"])
    return None

# ==== NEWS-SENTIMENT LADEN ===
def get_news_sentiment():
    url = f"https://finnhub.io/api/v1/news-sentiment?symbol=XAU&token={FINNHUB_API_KEY}"
    r = requests.get(url)
    data = r.json()
    try:
        return data["sentiment"]["bullishPercent"]
    except:
        return 50  # neutral default

# ==== SIGNAL FORMATTIERUNG ===
def generate_signal(price, sentiment):
    direction = "Long" if sentiment > 55 else "Short"
    tp = price * (1.008 if direction == "Long" else 0.992)
    sl = price * (0.995 if direction == "Long" else 1.005)
    timestamp = datetime.now(timezone.utc).strftime('%A, %d.%m.%Y %H:%M UTC')

    message = f"""
📊 Ich gehe **{direction}** in **XAUUSD** ({'Buy' if direction=='Long' else 'Sell'}) 
-----------------------------------------
➤ Entry: {price:.2f} 
➤ Take Profit: {tp:.2f} 
➤ Stop Loss: {sl:.2f} 
➤ Risk: 1% 
➤ Risk/Reward Ratio: 1.5% 
-----------------------------------------
🔷  **Lot** 
-----------------------------------------
➤  Lot bei 10K Konto: 0.054
➤  Lot bei 25K Konto: 0.135
➤  Lot bei 50K Konto: 0.27
➤  Lot bei 100K Konto: 0.541
➤  Lot bei 200K Konto: 1.081
➤  Lot bei 250K Konto: 1.351
➤  Lot bei 500K Konto: 2.703
➤  Lot bei 1M Konto: 5.405
➤  Contract size (Units per lot): 1
➤  {timestamp}
-----------------------------------------
<@&1107348452213534793>
"""
    return message

# ==== HAUPTSCHLEIFE – jede Minute senden ===
def main():
    while True:
        try:
            price = get_gold_price()
            sentiment = get_news_sentiment()
            if price is not None:
                msg = generate_signal(price, sentiment)
                bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode="Markdown")
        except Exception as e:
            bot.send_message(chat_id=CHAT_ID, text=f"❌ Fehler: {e}")
        time.sleep(60)

if __name__ == "__main__":
    main()
