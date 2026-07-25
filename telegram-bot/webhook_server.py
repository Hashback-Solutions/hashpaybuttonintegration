"""HashPay webhook receiver for the Telegram bot.

HashPay POSTs here when a payment completes. We:
  1. verify the X-Hashpay-Signature (HMAC-SHA256 of the raw body),
  2. look up which Telegram chat the payment's `reference` belongs to,
  3. activate the subscription and message the user.

HashPay must be able to reach this URL publicly. In development, expose it with
ngrok and set that URL as your webhook in the HashPay portal → Settings:

    ngrok http 8091
    # webhook URL:  https://<your-ngrok>.ngrok-free.app/webhook
"""
import hashlib
import hmac

import requests
from flask import Flask, request, abort

import store
from config import BOT_TOKEN, WEBHOOK_SECRET, WEBHOOK_HOST, WEBHOOK_PORT

app = Flask(__name__)


def verify_signature(raw_body: bytes, header: str) -> bool:
    """Constant-time check of 'sha256=<hex>' against HMAC(secret, raw_body)."""
    if not WEBHOOK_SECRET or not header:
        return False
    expected = "sha256=" + hmac.new(
        WEBHOOK_SECRET.encode(), raw_body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, header)


def notify(chat_id: int, text: str):
    requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=15,
    )


@app.post("/webhook")
def webhook():
    raw = request.get_data()  # RAW bytes — verify before parsing
    sig = request.headers.get("X-Hashpay-Signature", "")

    if not verify_signature(raw, sig):
        abort(401, "Invalid signature")

    payload = request.get_json(force=True, silent=True) or {}

    if payload.get("event") == "payment.success" and payload.get("ResponseCode") == 0:
        reference = payload.get("TransactionReference")
        amount    = payload.get("TransactionAmount")
        receipt   = payload.get("TransactionReceipt") or payload.get("TransactionID")

        row = store.get(reference)
        if row:
            # Sanity-check the amount against what the plan should cost.
            if int(amount) != int(row["amount"]):
                notify(row["chat_id"],
                       f"⚠️ Payment amount mismatch for {reference}. Please contact support.")
                return "", 200

            # Activate exactly once (safe if the webhook is delivered twice).
            activated = store.mark_paid(reference, str(receipt))
            if activated:
                notify(row["chat_id"],
                       f"✅ Payment received (Receipt {receipt}). Your Pro plan is now active — thank you!")

    # Always 2xx so HashPay stops retrying.
    return "", 200


@app.get("/")
def health():
    return "HashPay webhook receiver is up.", 200


if __name__ == "__main__":
    store.init()
    print(f"Webhook server on http://{WEBHOOK_HOST}:{WEBHOOK_PORT}/webhook")
    app.run(host=WEBHOOK_HOST, port=WEBHOOK_PORT)
