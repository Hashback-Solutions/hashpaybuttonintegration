"""Shared configuration for the Telegram bot + webhook server.

All values come from environment variables (see .env.example). Load them with
python-dotenv so `python bot.py` just works after you copy .env.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
BOT_TOKEN    = os.environ["BOT_TOKEN"]                 # from @BotFather
BOT_USERNAME = os.environ["BOT_USERNAME"].lstrip("@")  # e.g. "AcmeCloudBot"

# HashPay
ACCOUNT_ID     = os.environ.get("ACCOUNT_ID", "HP945692")   # your PUBLIC account id
API_BASE       = os.environ.get("API_BASE", "https://pay.hashback.co.ke")
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")       # portal → Settings

# Where the webhook server listens (HashPay must be able to reach this publicly,
# e.g. via ngrok during development).
WEBHOOK_HOST = os.environ.get("WEBHOOK_HOST", "0.0.0.0")
WEBHOOK_PORT = int(os.environ.get("WEBHOOK_PORT", "8091"))

# Local SQLite file both processes share (bot writes pending, webhook marks paid)
DB_PATH = os.environ.get("DB_PATH", "store.sqlite")

# The sample subscription plan shown on /start
PLAN = {
    "id":    "pro",
    "name":  "Pro",
    "price": 499,           # KES / month
    "perks": ["Unlimited projects", "Priority support", "Advanced analytics"],
}
