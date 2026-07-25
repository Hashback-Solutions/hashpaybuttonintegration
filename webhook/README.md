# Webhook Receiver

The webhook is the **source of truth** for a payment. Fulfil orders here — never
from the in-app / in-browser "success", which can be faked.

`webhook.php` is a standalone PHP receiver you can drop on any host. (The
Telegram sample has its own Python receiver in
[`../telegram-bot/webhook_server.py`](../telegram-bot/webhook_server.py).)

## What it does

1. Reads the **raw** request body.
2. Verifies the `X-Hashpay-Signature` header:
   `sha256=` + HMAC‑SHA256(raw body, your webhook secret), compared in
   constant time.
3. Checks the paid amount against the order's real price.
4. Fulfils the order **once** and returns `200`.

## Run locally

```bash
cd webhook
HASHPAY_WEBHOOK_SECRET=your_secret php -S localhost:8092
# expose it so HashPay can reach it:
ngrok http 8092
```

Set the webhook URL in HashPay portal → Settings to
`https://<your-ngrok>.ngrok-free.app/webhook.php`.

## The payload (success)

```json
{
  "event": "payment.success",
  "ResponseCode": 0,
  "TransactionReceipt": "SGH3XYZ123",
  "TransactionAmount": 499,
  "TransactionReference": "pro_1042",
  "Msisdn": 254701234567,
  "AccountID": "HP945692"
}
```

Replace `find_order()` / `mark_order_paid()` with your real database calls.
