"""Synthetic merchant-UPI payments, cashback credits and redemptions for super.money customers. Fixed seed.

Rules come from public sources (RESEARCH.md and research/teardown.md); behaviour rates are my assumptions:
- first 5 payments earn Rs 2-7, then mostly Rs 0.10 per payment (Play review, 30 Nov 2026)
- "up to 5%" on merchant UPI (app home, Play listing); Rs 380 -> Rs 0.75 (Play review, 12 Dec 2026)
- superCard: flat 3% on UPI (Play listing)
- Rs 10 minimum to redeem, cashback expires after 6 months (Rewards tab and FAQ screens, teardown)
- bank redemption only for superCard holders and select users, vouchers for the rest (cashback guide, 20 Dec 2026)
- a "Fair Usage Policy" cap exists but its size is not stated (help bot screen): Rs 30 a month is my assumption
"""
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
DATA = Path(__file__).parent / "data"
START, END = date(2026, 1, 1), date(2026, 12, 25)  # data cut: the day before this build

RULES = {
    "n_users": 1000,
    "segments": {"supercard": 0.12, "bank_select": 0.08, "voucher_only": 0.80},  # assumption
    "pay_per_day": 0.45,          # mean merchant payments a day per active user, assumption (~13 a month)
    "amount_median": 180, "amount_sigma": 0.9,   # rupees; small-ticket merchant UPI, assumption
    "headline_rate": 0.05,        # "up to 5% cashback"
    "supercard_rate": 0.03,       # flat 3% on UPI with superCard
    "starter_payments": 5, "starter_low": 2.0, "starter_high": 7.0,
    "standard_low": 0.10, "standard_high": 1.00,
    "p_boost": 0.10, "boost_cap": 25.0,  # occasional 1-5% boost, assumption
    "p_zero": 0.05,               # "dynamically determined": nothing at all, the screen can't know it in advance
    "monthly_cap": 30.0,          # Fair Usage cap for non-card users, assumption
    "min_redeem": 10.0, "expiry_days": 182, "remind_days": 30,
    "redeem_week_bank": 0.50, "redeem_week_voucher": 0.08,  # weekly chance of redeeming a balance >= min, assumption
    "churn_base": 0.002,          # daily chance a customer stops paying with the app, assumption
    "churn_per_surprise": 0.003,# added daily churn at 100% surprises in the last 5 payments, assumption
}
# With the screen: the same rules, but the customer is told the range first.
FIX = {"reminder_redeem": 0.40,   # weekly redeem chance once an expiry is under 30 days away, assumption
       "tiny_reward_drop": 0.05}  # payments lost when the screen shows under Rs 1, the trade-off, assumption


def reward(rng, P, segment, payment_no, amount, month_cash):
    """(state, received, shown_low, shown_high) for one merchant payment."""
    if segment == "supercard":
        r = round(amount * P["supercard_rate"], 2)
        return "supercard", r, r, r
    if month_cash >= P["monthly_cap"]:
        return "capped", 0.0, 0.0, 0.0
    if payment_no <= P["starter_payments"]:
        r = round(rng.uniform(P["starter_low"], P["starter_high"]), 2)
        state, low, high = "starter", P["starter_low"], P["starter_high"]
    else:
        u = rng.random()
        if u < P["p_zero"]:
            r = 0.0
        elif u < P["p_zero"] + P["p_boost"]:
            r = round(min(amount * rng.uniform(0.01, P["headline_rate"]), P["boost_cap"]), 2)
        elif rng.random() < 0.5:
            r = P["standard_low"]
        else:
            r = round(rng.uniform(P["standard_low"], P["standard_high"]), 2)
        state, low, high = "standard", P["standard_low"], P["standard_high"]
    return state, round(min(r, P["monthly_cap"] - month_cash), 2), low, high


def simulate(world="today", rules=None, fix=None):
    """Simulate every customer day by day. world="fix" applies the screen's behaviour changes."""
    P = {**RULES, **(rules or {})}
    F = {**FIX, **(fix or {})}
    seg_rng = random.Random(SEED)
    users, payments, credits = [], [], []
    names, weights = zip(*P["segments"].items())
    for uid in range(1, P["n_users"] + 1):
        rng = random.Random(SEED * 100003 + uid)  # one stream per customer, so both worlds start alike
        segment = seg_rng.choices(names, weights)[0]
        route = "voucher" if segment == "voucher_only" else "bank"
        signup = START + timedelta(days=rng.randrange(273))  # Jan to Sep 2026
        rate = rng.gammavariate(1.5, P["pay_per_day"] / 1.5)
        live, recent, n, churned, month_cash, month = [], [], 0, None, 0.0, None
        week_day = rng.randrange(7)
        d = signup
        while d <= END:
            if churned is None:
                surprise = sum(recent[-5:]) / 5 if recent else 0
                if rng.random() < P["churn_base"] + P["churn_per_surprise"] * surprise:
                    churned = d
            if (d.year, d.month) != month:
                month, month_cash = (d.year, d.month), 0.0
            for c in live:  # flag credits whose 30-day reminder day is today
                if (c["expires_on"] - d).days == P["remind_days"]:
                    c["reachable_at_reminder"] = int(sum(x["amount"] for x in live) >= P["min_redeem"])
            if churned is None:
                k = sum(1 for _ in range(4) if rng.random() < rate / 4)  # up to 4 payments a day
                for _ in range(k):
                    n += 1
                    amount = float(max(10, min(5000, round(rng.lognormvariate(math.log(P["amount_median"]), P["amount_sigma"])))))
                    state, got, low, high = reward(rng, P, segment, n, amount, month_cash)
                    if world == "fix" and high < 1 and rng.random() < F["tiny_reward_drop"]:
                        n -= 1
                        continue  # the customer saw a tiny reward and paid some other way
                    told = round(amount * (P["supercard_rate"] if segment == "supercard" else P["headline_rate"]), 2)
                    short_today = int(got < 0.5 * told)
                    short_fix = int(got < low - 1e-9)
                    recent.append(short_fix if world == "fix" else short_today)
                    month_cash += got
                    payments.append([0, uid, d, amount, n, state, got, told, low, high, short_today, short_fix])
                    if got > 0:
                        c = {"user_id": uid, "credited_on": d, "expires_on": d + timedelta(days=P["expiry_days"]),
                             "amount": got, "status": "live", "closed_on": "", "reachable_at_reminder": 0}
                        live.append(c)
                        credits.append(c)
            for c in [c for c in live if c["expires_on"] == d]:
                c["status"], c["closed_on"] = "expired", d
                live.remove(c)
            balance = sum(c["amount"] for c in live)
            if churned is None and d.weekday() == week_day and balance >= P["min_redeem"]:
                p = P["redeem_week_bank"] if route == "bank" else P["redeem_week_voucher"]
                if world == "fix" and any((c["expires_on"] - d).days <= P["remind_days"] for c in live):
                    p = max(p, F["reminder_redeem"])
                if rng.random() < p:
                    for c in live:
                        c["status"], c["closed_on"] = f"redeemed_{route}", d
                    live = []
            d += timedelta(days=1)
        users.append([uid, signup, segment, route, churned or ""])
    for i, p in enumerate(payments, 1):
        p[0] = i
    return users, payments, credits


def _write(name, header, rows):
    with (DATA / name).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def generate() -> Path:
    DATA.mkdir(exist_ok=True)
    users, payments, credits = simulate("today")
    _write("users.csv", ["user_id", "signup_on", "segment", "route", "churned_on"], users)
    _write("payments.csv", ["payment_id", "user_id", "paid_on", "amount", "payment_no", "state", "reward",
                            "told_today", "shown_low", "shown_high", "short_today", "short_fix"], payments)
    _write("credits.csv", ["credit_id", "user_id", "credited_on", "expires_on", "amount", "status", "closed_on",
                           "reachable_at_reminder"],
           [[i, c["user_id"], c["credited_on"], c["expires_on"], c["amount"], c["status"], c["closed_on"],
             c["reachable_at_reminder"]] for i, c in enumerate(credits, 1)])
    return DATA / "payments.csv"


if __name__ == "__main__":
    print(f"wrote {generate()}")
