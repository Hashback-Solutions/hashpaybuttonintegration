"""HashPay × Telegram — subscription checkout bot.

Flow:
  /start                → shows the Pro subscription card + a "Pay" button
  tap "Pay"             → we generate a HashPay payment link for the exact
                          amount, remember who tapped it, and reply with a
                          button that opens the hosted payment page
  user pays             → the webhook server (webhook_server.py) confirms and
                          messages the user "subscription active"
  /start paid_<ref>     → the user is bounced back here after paying (nice UX;
                          the real confirmation is the webhook)

Run:  python bot.py         (polling — no public URL needed for the bot itself)
Also run the webhook server so payments get confirmed:  python webhook_server.py
"""
import asyncio
import requests

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CommandHandler, CallbackQueryHandler,
                          ContextTypes)

import store
from config import BOT_TOKEN, BOT_USERNAME, ACCOUNT_ID, API_BASE, PLAN


# ── HashPay: generate a payment link (blocking → run off the event loop) ──────
def _create_link(amount: int, reference: str, title: str, redirect_url: str) -> dict:
    # Public endpoint — authenticated by the PUBLIC account_id only.
    # Creating a link does NOT charge a credit and does NOT push STK yet.
    r = requests.post(f"{API_BASE}/link/bot", json={
        "account_id":   ACCOUNT_ID,
        "amount":       amount,
        "reference":    reference,
        "title":        title,
        "redirect_url": redirect_url,
    }, timeout=20)
    r.raise_for_status()
    return r.json()


async def create_link(**kwargs) -> dict:
    return await asyncio.to_thread(_create_link, **kwargs)


# ── /start ────────────────────────────────────────────────────────────────────
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    # Returning from a payment? redirect_url = t.me/<bot>?start=paid_<ref>
    if ctx.args and ctx.args[0].startswith("paid_"):
        ref = ctx.args[0][5:]
        row = store.get(ref)
        if row and row["status"] == "paid":
            await update.message.reply_text("✅ You're all set — your Pro plan is active!")
        else:
            await update.message.reply_text("Thanks! We're confirming your payment… you'll get a message here the moment it lands.")
        return

    perks = "\n".join(f"• {p}" for p in PLAN["perks"])
    text = (
        f"*Acme Cloud — {PLAN['name']} plan*\n"
        f"*KES {PLAN['price']}* / month\n\n"
        f"{perks}\n\n"
        f"Tap below to subscribe with M-PESA."
    )
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(f"💳 Subscribe — KES {PLAN['price']}",
                             callback_data=f"sub:{PLAN['id']}"),
    ]])
    await update.message.reply_markdown(text, reply_markup=keyboard)


# ── "Pay" tapped → make a link, remember the chat, send the pay button ────────
async def on_subscribe(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    chat_id = query.message.chat_id

    # reference = "{plan}_{telegram_user_id}" — comes back on the webhook so we
    # know exactly who paid for what.
    reference = f"{PLAN['id']}_{query.from_user.id}"
    redirect_url = f"https://t.me/{BOT_USERNAME}?start=paid_{reference}"

    await query.edit_message_text("⏳ Creating your secure payment link…")

    try:
        res = await create_link(
            amount=PLAN["price"],
            reference=reference,
            title=f"Acme Cloud {PLAN['name']}",
            redirect_url=redirect_url,
        )
    except Exception as e:
        await query.edit_message_text(f"❌ Couldn't start payment: {e}")
        return

    link = res.get("url")
    if not res.get("success") or not link:
        await query.edit_message_text("❌ " + res.get("message", "Couldn't create payment link."))
        return

    # Remember who this reference belongs to, so the webhook can notify them.
    store.save_pending(reference, chat_id, PLAN["id"], PLAN["price"])

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(f"💳 Pay KES {PLAN['price']} with M-PESA", url=link),
    ]])
    await query.edit_message_text(
        "Tap to pay securely. You'll get an M-PESA prompt on your phone, and a "
        "confirmation right here once it's done.\n\n"
        "_This link is valid for 1 hour._",
        parse_mode="Markdown",
        reply_markup=keyboard,
    )


def main():
    store.init()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_subscribe, pattern=r"^sub:"))
    print("Bot running (polling). Press Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    main()
