"""
TradingView → Telegram Alert Relay
Bot: @haroliniiiii_bot
"""

import os
import json
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

BOT_TOKEN = "8794168678:AAFKfElKm0G6D3AqySRQaVya4CkEgXjjzsE"
CHAT_ID   = "1692664146"

TELEGRAM_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

EMOJI = {"LONG": "🟢", "SHORT": "🔴"}

def send_telegram(text: str) -> bool:
    payload = {
        "chat_id":    CHAT_ID,
        "text":       text,
        "parse_mode": "HTML",
    }
    try:
        r = requests.post(TELEGRAM_URL, json=payload, timeout=10)
        return r.status_code == 200
    except Exception as e:
        print(f"[Telegram error] {e}")
        return False

def format_message(data: dict) -> str:
    direction = data.get("direction", "?")
    symbol    = data.get("symbol",    "?")
    tf        = data.get("tf",        "?")
    price     = data.get("price",     "?")
    reason    = data.get("reason",    "CVD Div + IFVG")
    time_str  = data.get("time",      "")
    emoji     = EMOJI.get(direction, "⚪")

    tf_label = {
        "1":  "1 min",
        "5":  "5 min",
        "15": "15 min",
        "60": "1 hr",
    }.get(tf, tf + " min")

    lines = [
        f"{emoji} <b>{direction} SIGNAL</b>",
        f"",
        f"📊 <b>Symbol:</b> {symbol}",
        f"⏱  <b>Timeframe:</b> {tf_label}",
        f"💵 <b>Price:</b> {price}",
        f"📌 <b>Setup:</b> {reason}",
    ]
    if time_str:
        lines.append(f"🕐 <b>Time:</b> {time_str}")

    return "\n".join(lines)

@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        if request.is_json:
            data = request.get_json()
        else:
            raw  = request.get_data(as_text=True).strip()
            data = json.loads(raw)
    except Exception as e:
        print(f"[Parse error] {e}")
        return jsonify({"error": "Bad payload"}), 400

    print(f"[Received] {data}")
    msg = format_message(data)
    ok  = send_telegram(msg)

    return jsonify({"status": "sent" if ok else "telegram_error"}), 200 if ok else 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200

@app.route("/test", methods=["GET"])
def test():
    ok = send_telegram("✅ <b>Bot is live!</b>\n\nYour TradingView alerts will appear here.")
    return jsonify({"status": "sent" if ok else "failed"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
