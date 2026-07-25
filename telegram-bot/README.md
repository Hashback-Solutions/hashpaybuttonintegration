# Telegram Bot — Subscription Checkout

A bot where `/start` shows a **Pro subscription** card with a **Pay** button.
Tapping it generates a HashPay payment link, sends the user to pay, and a
**webhook** activates the subscription and notifies them in the chat.

```
/start ─▶ [ Subscribe — KES 499 ]
            │  tap
            ▼
        generate payment link  ─▶  [ 💳 Pay KES 499 ]  ─▶ hosted payment page
                                                              │ pays with M-PESA
                                                              ▼
                                        webhook_server.py  ◀── payment.success
                                                              │
                                                              ▼
                                        "✅ Your Pro plan is now active"
```

## Setup

```bash
cd telegram-bot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then edit .env
```

Fill in `.env`:

- `BOT_TOKEN`, `BOT_USERNAME` — from [@BotFather](https://t.me/BotFather).
- `ACCOUNT_ID` — your **public** HashPay account id.
- `WEBHOOK_SECRET` — from HashPay portal → Settings (used to verify webhooks).

## Run (two processes)

**1) The bot** (polling — no public URL needed):

```bash
python bot.py
```

**2) The webhook receiver** (must be reachable by HashPay):

```bash
python webhook_server.py
# in another terminal, expose it during development:
ngrok http 8091
```

Then set your webhook URL in the HashPay portal → Settings to
`https://<your-ngrok>.ngrok-free.app/webhook`.

## Files

| File | Role |
|---|---|
| `bot.py` | `/start` checkout, generates the link on tap, sends the Pay button |
| `webhook_server.py` | Verifies the signature, activates the plan, messages the user |
| `store.py` | Maps `reference → chat_id` (SQLite) so the webhook knows who paid |
| `config.py` | Loads settings from `.env` |

## Why a webhook (and not the button tap)?

The `?start=paid_…` return is just nice UX — anyone could open it without
paying. The subscription is only activated inside `webhook_server.py`, after the
signature is verified and the amount matches. **Never trust the client.**
