# backend/seed.py
"""Create a demo account with a small portfolio so the app can be explored locally.

Usage (from the backend directory, with .env configured):
    python seed.py

Safe to run more than once: an existing demo account is left as it is.
"""
import asyncio

from sqlalchemy import select

from database import init_db, AsyncSessionLocal
from models import Position, User
from services.auth import hash_password

DEMO_EMAIL = "demo@zenith.app"
DEMO_PASSWORD = "demo1234"  # local demo only, never a real credential

DEMO_POSITIONS = [
    # ticker, company, shares, avg_cost, color
    ("AAPL", "Apple Inc.", 15, 193.20, "#4a9eff"),
    ("NVDA", "NVIDIA Corp.", 8, 197.50, "#a78bfa"),
    ("MSFT", "Microsoft Corp.", 10, 420.00, "#34d399"),
    ("TSLA", "Tesla Inc.", 12, 180.00, "#f59e0b"),
    ("META", "Meta Platforms", 6, 560.00, "#f87171"),
]


async def seed() -> None:
    await init_db()
    async with AsyncSessionLocal() as db:
        existing = await db.scalar(select(User).where(User.email == DEMO_EMAIL))
        if existing:
            print(f"Demo account already exists: {DEMO_EMAIL}")
            return

        user = User(
            email=DEMO_EMAIL,
            password_hash=hash_password(DEMO_PASSWORD),
            full_name="Demo User",
            subscription_tier="operator",
        )
        db.add(user)
        await db.flush()

        for ticker, company, shares, avg_cost, color in DEMO_POSITIONS:
            db.add(Position(
                user_id=user.id,
                ticker=ticker,
                company=company,
                shares=shares,
                avg_cost=avg_cost,
                color=color,
            ))
        await db.commit()
    print(f"Created demo account {DEMO_EMAIL} / {DEMO_PASSWORD} with {len(DEMO_POSITIONS)} positions.")


if __name__ == "__main__":
    asyncio.run(seed())
