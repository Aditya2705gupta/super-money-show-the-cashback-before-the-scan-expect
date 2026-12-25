"""Sizing: runs the same synthetic customers twice, today and with the expected-cashback screen, and writes
app/cashback.json for the prototype. Every number in the README, deck and prototype comes from here or the SQL."""
import json
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

from generate_dataset import END, FIX, RULES, simulate

ROOT = Path(__file__).parent
BANDS = [(0, 100, "Under ₹100"), (100, 300, "₹100 to ₹299"), (300, 1000, "₹300 to ₹999"), (1000, 1e9, "₹1,000 or more")]


def band(amount):
    return next(label for lo, hi, label in BANDS if lo <= amount < hi)


def world_stats(world, rules=None, fix=None):
    users, payments, credits = simulate(world, rules, fix)
    seg = {u[0]: u[2] for u in users}
    n = len(users)
    pay = [p for p in payments]
    # user-months with at least one payment, Feb to Nov (full months after the first signups)
    months = defaultdict(set)
    for p in pay:
        months[(p[2].year, p[2].month)].add(p[1])
    active_months = sum(len(v) for k, v in months.items() if 2 <= k[1] <= 11)
    pays_in = sum(1 for p in pay if 2 <= p[2].month <= 11)
    oct_payers = months[(2026, 10)]
    nov_retained = months[(2026, 11)] & oct_payers  # paid in both October and November
    nov_cash = sum(p[6] for p in pay if p[2].month == 11)
    expired = sum(c["amount"] for c in credits if c["status"] == "expired")
    cash = sum(p[6] for p in pay)
    short_col = 11 if world == "fix" else 10
    return {
        "users": n, "payments": len(pay),
        "short_pct": 100 * sum(p[short_col] for p in pay) / len(pay),
        "payments_per_active_month": pays_in / active_months,
        "nov_payers": len(months[(2026, 11)]),
        "nov_retained": len(nov_retained),
        "nov_cashback_per_retained": nov_cash / len(nov_retained),
        "expired_per_1000": 1000 * expired / n,
        "cashback_paid": cash,
        "_raw": (users, payments, credits, seg),
    }


def wallet(credits, uid, route, today=END):
    live = [c for c in credits if c["user_id"] == uid and c["status"] == "live"]
    soon = [c for c in live if c["expires_on"] <= today + timedelta(days=30)]
    total = sum(c["amount"] for c in live)
    return {
        "balance": round(total, 2),
        "bank": round(total, 2) if route == "bank" else 0.0,
        "voucher": round(total, 2) if route == "voucher" else 0.0,
        "expiring_30d": round(sum(c["amount"] for c in soon), 2),
        "next_expiry": min(c["expires_on"] for c in soon).isoformat() if soon else None,
        "last_expiry": max((c["expires_on"] for c in live), default=None) and max(c["expires_on"] for c in live).isoformat(),
    }


def personas(users, payments, credits):
    """Three sample customers from the data: a voucher-only regular, a new customer, a superCard holder."""
    last = {}
    for p in payments:
        last[p[1]] = p
    out = []
    picks = [("voucher_only", "standard", "Regular payer, vouchers only"),
             ("voucher_only", "starter", "New customer, first payments"),
             ("supercard", "supercard", "superCard holder")]
    for segment, state, label in picks:
        cands = [u for u in users if u[2] == segment and u[4] == "" and u[0] in last and last[u[0]][5] == state]
        if state == "starter":  # someone still inside the first 5
            cands = [u for u in cands if last[u[0]][4] <= 3]
        if not cands and state == "starter":  # nobody mid-starter on the cut day: take the newest signup
            cands = sorted([u for u in users if u[2] == segment and u[0] in last], key=lambda u: u[1])[-1:]
        u = max(cands, key=lambda u: sum(c["amount"] for c in credits if c["user_id"] == u[0] and c["status"] == "live"))
        lp = last[u[0]]
        month_cash = sum(p[6] for p in payments if p[1] == u[0] and (p[2].year, p[2].month) == (END.year, END.month))
        out.append({"label": label, "user_id": u[0], "segment": segment, "route": u[3],
                    "payments_so_far": lp[4] if state != "starter" else min(lp[4], 3),
                    "month_cashback": round(month_cash, 2), "wallet": wallet(credits, u[0], u[3])})
    return out


def aggregates(payments, seg):
    """Shortfall counts by customer group, amount band and reward state, for the team view's filters."""
    agg = defaultdict(lambda: [0, 0, 0, 0.0, 0.0])
    for p in payments:
        k = (seg[p[1]], band(p[3]), p[5])
        a = agg[k]
        a[0] += 1; a[1] += p[10]; a[2] += p[11]; a[3] += p[7]; a[4] += p[6]
    return [{"segment": k[0], "band": k[1], "state": k[2], "payments": v[0], "short_today": v[1],
             "short_fix": v[2], "told": round(v[3], 2), "received": round(v[4], 2)} for k, v in sorted(agg.items())]


def expiry_rows(users, credits):
    """Cashback credited and expired unused, by customer group."""
    seg = {u[0]: u[2] for u in users}
    rows = defaultdict(lambda: {"users": 0, "credited": 0.0, "expired": 0.0})
    for u in users:
        rows[u[2]]["users"] += 1
    for c in credits:
        r = rows[seg[c["user_id"]]]
        r["credited"] += c["amount"]
        r["expired"] += c["amount"] if c["status"] == "expired" else 0
    return {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in rows.items()}


def main():
    today, fix = world_stats("today"), world_stats("fix")
    users, payments, credits, seg = today["_raw"]
    out = {
        "data_cut": END.isoformat(),
        "rules": {k: RULES[k] for k in ["headline_rate", "supercard_rate", "starter_payments", "starter_low", "starter_high",
                                        "standard_low", "standard_high", "monthly_cap", "min_redeem", "expiry_days",
                                        "p_boost", "p_zero", "boost_cap"]},
        "fix_assumptions": FIX,
        "summary": {
            "users": today["users"], "payments": today["payments"],
            "short_today_pct": round(sum(p[10] for p in payments) / len(payments) * 100, 1),
            "short_fix_pct": round(sum(p[11] for p in payments) / len(payments) * 100, 1),
        },
        "worlds": {w: {k: round(v, 2) for k, v in s.items() if not k.startswith("_")} for w, s in (("today", today), ("fix", fix))},
        "agg": aggregates(payments, seg),
        "expiry": {"today": expiry_rows(users, credits), "fix": expiry_rows(fix["_raw"][0], fix["_raw"][2])},
        "personas": personas(users, payments, credits),
    }
    (ROOT / "app" / "cashback.json").write_text(json.dumps(out, indent=1, default=str))
    s, t, f = out["summary"], out["worlds"]["today"], out["worlds"]["fix"]
    print(f"{s['payments']} payments by {s['users']} synthetic customers")
    print(f"short of what was told before paying: {s['short_today_pct']}% today -> {s['short_fix_pct']}% with the screen")
    print(f"expired unused per 1,000 users: Rs {t['expired_per_1000']:,.0f} today -> Rs {f['expired_per_1000']:,.0f} with reminder")
    print(f"payments per active customer-month (Feb-Nov): {t['payments_per_active_month']} -> {f['payments_per_active_month']}")
    print(f"November payers: {t['nov_payers']} -> {f['nov_payers']}; retained from October: {t['nov_retained']} -> {f['nov_retained']}")
    print(f"November cashback per retained payer: Rs {t['nov_cashback_per_retained']} -> Rs {f['nov_cashback_per_retained']}")
    print(f"cashback paid: Rs {t['cashback_paid']:,.0f} -> Rs {f['cashback_paid']:,.0f}")
    return out


if __name__ == "__main__":
    main()
