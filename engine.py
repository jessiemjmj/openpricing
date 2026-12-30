"""Exact rational arithmetic. Rates are percentage points."""
from fractions import Fraction as F
from math import ceil
from collections import defaultdict
import re


def number(value):
    s = str(value).strip()
    if not re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,8})?', s):
        raise ValueError("Expected nonnegative decimal (12 digits, 8 decimals max)")
    return F(s)


def quote(rows, mode="margin", value="30", group=""):
    rate = number(value)
    if mode not in ("margin", "markup", "fixed") or (mode == "margin" and rate >= 100):
        raise ValueError("Invalid strategy or margin ≥ 100%")
    if mode == "fixed" and (not rate or (rate*100).denominator != 1):
        raise ValueError("Fixed price must be positive with at most two decimals")
    buckets = defaultdict(list)
    for row in rows:
        key = row.get(group, "").strip() if group else "All"
        if not key:
            raise ValueError("Missing group column or value")
        buckets[key].append(row)
    if not buckets:
        raise ValueError("No rows")
    results = []
    for key, items in buckets.items():
        def average(column):
            weights = [number(r.get(column, "")) for r in items]
            if not sum(weights):
                raise ValueError("Each group needs positive total usage in both scenarios")
            return sum(number(r.get("cost", ""))*w for r,w in zip(items, weights))/sum(weights)

        cost, stress = average("usage"), average("scenario")
        price = rate
        if mode == "margin":
            price = cost / (1-rate/100)
        elif mode == "markup":
            price = cost * (1+rate/100)
        price = F(ceil(price*100), 100)
        if not price:
            raise ValueError("Zero price has undefined margin")
        results.append(dict(group=key, cost=round(float(cost), 8), price=float(price),
                            margin=round(float(100*(1-cost/price)), 2),
                            scenario_cost=round(float(stress), 8),
                            scenario_margin=round(float(100*(1-stress/price)), 2)))
    return results
