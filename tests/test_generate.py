"""Smoke tests -- Week 3 turns these into a proper pytest suite.

Run now with:  python -m pytest   (after: python -m pip install pytest)
"""

from transaction_insights.generate import generate


def test_generates_requested_rows():
    assert len(generate(100)) >= 100


def test_amounts_are_positive():
    assert all(t.amount_inr > 0 if "-R" not in t.transaction_id else t.amount_inr < 0 for t in generate(500))


def test_same_seed_same_data():
    assert generate(50, seed=7) == generate(50, seed=7)
