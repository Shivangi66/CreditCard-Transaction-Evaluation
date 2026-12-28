"""Synthetic card-transaction generator (Week 1 scaffold).

Run:  python -m transaction_insights.generate --rows 10000 --out data/transactions.csv

Everything here is invented data. Never put real or employer data in this project.
"""

from __future__ import annotations

import argparse
import csv
import random
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path

# category -> (merchants, typical amount range in INR)
CATEGORIES: dict[str, tuple[list[str], tuple[float, float]]] = {
    "groceries": (["FreshMart", "DailyNeeds", "GreenBasket"], (150, 4500)),
    "dining": (["SpiceRoute", "CafeAroma", "BurgerBarn"], (200, 3500)),
    "travel": (["SkyWays", "RailGo", "StayInn"], (800, 45000)),
    "electronics": (["TechZone", "GadgetHub"], (999, 85000)),
    "utilities": (["PowerGrid", "AquaServe", "NetConnect"], (300, 6000)),
    "fashion": (["StyleKart", "UrbanThread"], (499, 12000)),
    "healthcare": (["CarePlus","MediQuick", "HealthNest"], (1000,1500))
}

CHANNELS = ["online", "pos", "atm"]
CHANNEL_WEIGHTS = [0.45, 0.45, 0.10]
STATUSES = ["approved", "declined", "reversed"]
STATUS_WEIGHTS = [0.92, 0.06, 0.02]
CURRENCIES = ["INR","USD","MXN"]
CURRENCY_WEIGHTS = [0.95, 0.04, 0.01]


@dataclass
class Transaction:
    transaction_id: str
    cardholder_id: str
    merchant: str
    category: str
    amount_inr: float
    timestamp: str  # ISO 8601
    channel: str
    status: str
    currency_orig: str


def generate(rows: int, seed: int = 42) -> list[Transaction]:
    rng = random.Random(seed)  # fixed seed => reproducible data, like a test fixture
    cardholders = [f"CH{1000 + i}" for i in range(500)]
    start = datetime(2026, 11, 1)
    txns: list[Transaction] = []
    k = round(len(cardholders) * 0.02)   # 2% of 500 = 10
    burst_cardholders = rng.sample(cardholders, k)

    for i in range(rows):
        category = rng.choice(list(CATEGORIES))
        merchants, (low, high) = CATEGORIES[category]
        # Most amounts cluster at the low end; a few are large. Real card data
        # is skewed like this too -- a uniform distribution would look fake.
        amount = round(low + (high - low) * rng.random() ** 2, 2)
        ts = start + timedelta(
            days=rng.randint(0, 59),
            hours=rng.choices(range(24), weights=[1]*6 + [3]*4 + [5]*4 + [4]*6 + [2]*4)[0],
            minutes=rng.randint(0, 59),
        )
        txn = Transaction(
                transaction_id=f"TXN{i:06d}",
                cardholder_id=rng.choice(cardholders),
                merchant=rng.choice(merchants),
                category=category,
                amount_inr=amount,
                timestamp=ts.isoformat(timespec="seconds"),
                channel=rng.choices(CHANNELS, weights=CHANNEL_WEIGHTS)[0],
                status=rng.choices(STATUSES, weights=STATUS_WEIGHTS)[0],
                currency_orig=rng.choices(CURRENCIES, weights=CURRENCY_WEIGHTS)[0]
            )

        txns.append(txn)
        # Exercise 3: if status == "reversed", also append a reversal row.
        if txn.status == "reversed":
            new_time = ts + timedelta(seconds=rng.randint(0, 7200))
            txns.append(
            Transaction(
                transaction_id=txn.transaction_id+"-R",
                cardholder_id=txn.cardholder_id,
                merchant=txn.merchant,
                category=txn.category,
                amount_inr=-txn.amount_inr,
                timestamp=new_time.isoformat(timespec="seconds"),
                channel=txn.channel,
                status="approved",
                currency_orig=txn.currency_orig
            )
        )
            
    burst_id = 0
    # Exercise 4: add velocity bursts for ~2% of cardholders.
    for cardholder_id in burst_cardholders:
        ts_vel = start + timedelta(
                days=rng.randint(0, 59),
                hours=rng.choices(range(24), weights=[1]*6 + [3]*4 + [5]*4 + [4]*6 + [2]*4)[0],
                minutes=rng.randint(0, 59),
                )
        currency_vel = rng.choices(CURRENCIES, weights=CURRENCY_WEIGHTS)[0]
        for j in range(rng.randint(8, 15)):
            category_vel = rng.choice(list(CATEGORIES))
            merchants_vel, (low, high) = CATEGORIES[category_vel]
                
            txns.append(
            Transaction(
                transaction_id=f"VEL{burst_id:06d}",
                cardholder_id=cardholder_id,
                merchant=rng.choice(merchants_vel),
                category=category_vel,
                amount_inr=round(rng.uniform(1, 100), 2),
                timestamp=(ts_vel + timedelta(seconds=rng.randint(0, 600))).isoformat(timespec="seconds"),
                channel="online",
                status="approved",
                currency_orig=currency_vel
                )
            )
            burst_id += 1

    txns.sort(key=lambda t: t.timestamp)
    return txns


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("data/transactions.csv"))
    args = parser.parse_args()

    txns = generate(args.rows, seed=args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(asdict(txns[0]).keys()))
        writer.writeheader()
        writer.writerows(asdict(t) for t in txns)
    print(f"Wrote {len(txns):,} transactions to {args.out}")


if __name__ == "__main__":
    main()
