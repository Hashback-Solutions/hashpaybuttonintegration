# HashPay Integration Samples

Ready-to-run examples showing how to accept **M-PESA** payments with
[HashPay](https://www.hashback.co.ke) across every surface:

| Sample | What it shows |
|---|---|
| [`web/`](web/) | The drop-in **Pay button** on a web page — including **client-side amount verification** before you trust a result |
| [`telegram-bot/`](telegram-bot/) | A **Telegram bot** where `/start` shows a subscription checkout; tapping **Pay** generates a payment link and redirects the user to pay, then a **webhook** confirms and activates the subscription |
| [`android/`](android/) | A **native Android** "Pay" button — tap → generate link → open the hosted payment page |
| [`webhook/`](webhook/) | A standalone **webhook receiver** (PHP) that verifies the `X-Hashpay-Signature` and fulfils the order |

> Full product docs: **https://www.hashback.co.ke/documentation**

---

## The idea in one picture

```
                        ┌──────────────────────────────┐
   Customer taps Pay ──▶│  Your app / bot / web page   │
                        └──────────────┬───────────────┘
                                       │  (bot & mobile) generate a link
                                       ▼
                        ┌──────────────────────────────┐
                        │  HashPay hosted payment page  │  ← customer enters
                        │     www.hashback.co.ke/pay    │    phone + M-PESA PIN
                        └──────────────┬───────────────┘
                                       │  payment.success (signed)
                                       ▼
                        ┌──────────────────────────────┐
                        │   Your webhook  → fulfil      │  ← the ONLY place you
                        └──────────────────────────────┘    should release goods
```

**Two integration styles:**

- **Web** embeds `hashpay.js` and opens an M-PESA popup in the page.
- **Bots & native apps** can't render that popup, so they **generate a payment
  link** and send the customer to the hosted page. A tapped button becomes a
  link; the link opens the payment page.

**Golden rule:** the customer's device can be tampered with, so treat the
on-screen "success" as a hint. **Only release goods, services or a subscription
after your webhook receives `payment.success`** — see [`webhook/`](webhook/).

---

## Configuration

Every sample reads the same handful of values. Copy the example env files and
fill in your own:

| Value | What it is | Sample used here |
|---|---|---|
| `ACCOUNT_ID` | Your **public** HashPay account id (safe to ship) | `HP945692` |
| `API_BASE` | Where the button endpoints live | `https://pay.hashback.co.ke` |
| `WEBHOOK_SECRET` | Signs your webhooks — from the HashPay portal → Settings | — |
| `BOT_TOKEN` | Telegram bot token from [@BotFather](https://t.me/BotFather) | — |

Your **secret `api_key` never appears in any client** (app, bot or web page) —
only the public `account_id` does.

## Quick start

- Web: open [`web/index.html`](web/index.html) in a browser.
- Telegram bot: see [`telegram-bot/README.md`](telegram-bot/README.md).
- Webhook: see [`webhook/README.md`](webhook/README.md).
- Android: see [`android/README.md`](android/README.md).

## License

MIT — see [LICENSE](LICENSE).
