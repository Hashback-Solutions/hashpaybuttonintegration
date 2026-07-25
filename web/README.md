# Web — Pay Button

A single HTML page showing the drop-in HashPay button and, importantly, the
**client-side amount check** you should always do in `onSuccess`.

## Run it

Just open [`index.html`](index.html) in a browser (or serve the folder):

```bash
# from this folder
python3 -m http.server 8080
# then visit http://localhost:8080
```

## What to look at

1. **Load the library** — one line:
   ```html
   <script src="https://pay.hashback.co.ke/hashpay.js"></script>
   ```

2. **Open the popup** with your **public** `account_id` and the amount:
   ```js
   HashPay.setup({ account: 'HP945692', amount: 499, reference: 'pro_web_123',
                   source: 'web', onSuccess: ... }).openIframe();
   ```

3. **Check the amount before trusting the result.** The amount lives in the
   page and could be edited in dev tools, so in `onSuccess` we compare the paid
   amount against the plan's real price:
   ```js
   if (Number(txn.amount) !== Number(expectedAmount)) return; // don't unlock
   ```

## Important

The browser result is only a hint. **Activate the plan on your server from the
webhook** (`payment.success`), not from `onSuccess`. See [`../webhook/`](../webhook/).
