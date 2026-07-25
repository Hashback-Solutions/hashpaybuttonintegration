"""Tiny SQLite store shared by bot.py and webhook_server.py.

Maps a payment `reference` → the Telegram chat that started it, so when the
webhook confirms `payment.success` we know who to notify and what to activate.
"""
import sqlite3
from contextlib import contextmanager

from config import DB_PATH


@contextmanager
def _db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init():
    with _db() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS subscriptions (
                reference  TEXT PRIMARY KEY,
                chat_id    INTEGER NOT NULL,
                plan       TEXT    NOT NULL,
                amount     INTEGER NOT NULL,
                status     TEXT    NOT NULL DEFAULT 'pending',
                receipt    TEXT,
                created_at TEXT    NOT NULL DEFAULT (datetime('now'))
            )
        """)


def save_pending(reference: str, chat_id: int, plan: str, amount: int):
    with _db() as c:
        c.execute(
            "INSERT OR REPLACE INTO subscriptions (reference, chat_id, plan, amount, status) "
            "VALUES (?, ?, ?, ?, 'pending')",
            (reference, chat_id, plan, amount),
        )


def get(reference: str):
    with _db() as c:
        row = c.execute(
            "SELECT * FROM subscriptions WHERE reference = ?", (reference,)
        ).fetchone()
        return dict(row) if row else None


def mark_paid(reference: str, receipt: str):
    """Mark paid exactly once. Returns the row if this call flipped it, else None
    (so the webhook is safe to receive twice)."""
    with _db() as c:
        cur = c.execute(
            "UPDATE subscriptions SET status = 'paid', receipt = ? "
            "WHERE reference = ? AND status != 'paid'",
            (receipt, reference),
        )
        if cur.rowcount == 0:
            return None
        row = c.execute(
            "SELECT * FROM subscriptions WHERE reference = ?", (reference,)
        ).fetchone()
        return dict(row) if row else None
