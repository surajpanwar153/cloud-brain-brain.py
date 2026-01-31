import os
import json
import requests
from flask import Flask, request

# ===============================
# CLOUD BRAIN — IMMUTABLE CORE
# ===============================

APP = Flask(__name__)

# -------- CONFIG (ENV ONLY) --------
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN")
WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")
ALLOWED_NUMBER = os.environ.get("ALLOWED_NUMBER")

LAPTOP_BRAIN_URL = os.environ.get("LAPTOP_BRAIN_URL")  # http://IP:8765

# -------- WhatsApp Verification --------
@APP.route("/webhook", methods=["GET"])
def verify():
    if (
        request.args.get("hub.mode") == "subscribe"
        and request.args.get("hub.verify_token") == VERIFY_TOKEN
    ):
        return request.args.get("hub.challenge"), 200
    return "Forbidden", 403

# -------- Incoming Messages --------
@APP.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    try:
        message = data["entry"][0]["changes"][0]["value"]["messages"][0]
    except:
        return "OK", 200

    sender = message["from"]
    text = message.get("text", {}).get("body", "").lower()

    if sender != ALLOWED_NUMBER:
        return "OK", 200

    response_text = handle_command(text)
    send_whatsapp(sender, response_text)
    return "OK", 200

# -------- Command Brain --------
def handle_command(text):
    if "status" in text:
        return check_laptop_status()

    if any(word in text for word in ["build", "create", "make"]):
        return send_task_to_laptop({"command": text})

    return "🧠 Brain online. Command received."

# -------- Laptop Bridge --------
def check_laptop_status():
    try:
        r = requests.get(f"{LAPTOP_BRAIN_URL}/health", timeout=3)
        return f"💻 Laptop Brain Online\nState: {r.json().get('state')}"
    except:
        return "💤 Laptop Brain Offline"

def send_task_to_laptop(task):
    try:
        r = requests.post(f"{LAPTOP_BRAIN_URL}/task", json=task, timeout=5)
        return "⚡ Task sent to Laptop Brain"
    except:
        return "❌ Laptop Brain not reachable"

# -------- WhatsApp Sender --------
def send_whatsapp(to, text):
    url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "text": {"body": text}
    }
    requests.post(url, headers=headers, json=payload)

# -------- Run --------
if __name__ == "__main__":
    APP.run(host="0.0.0.0", port=10000)
