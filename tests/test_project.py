import os
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from generate_dataset import RULES, generate, reward, simulate  # noqa: E402
from helpers import load, queries, run  # noqa: E402

SMALL = {"n_users": 300}


def short_pct(payments, col):
    return 100 * sum(p[col] for p in payments) / len(payments)


def test_data_reproduces():
    assert generate().read_text() == generate().read_text()


def test_queries_are_named():
    assert queries(), "sql/queries.sql has no '-- name:' queries"


def test_reward_rules_match_the_public_figures():
    rng = random.Random(1)
    assert reward(rng, RULES, "supercard", 50, 380, 0)[1] == 11.40  # flat 3% on Rs 380
    state, got, low, high = reward(rng, RULES, "voucher_only", 2, 380, 0)
    assert state == "starter" and 2 <= got <= 7 and (low, high) == (2, 7)
    assert reward(rng, RULES, "voucher_only", 50, 380, RULES["monthly_cap"])[:2] == ("capped", 0.0)
    gots = [reward(rng, RULES, "voucher_only", 50, 380, 0)[1] for _ in range(2000)]
    assert max(gots) <= RULES["boost_cap"] and sum(g == 0.10 for g in gots) > 500


def test_screen_cuts_surprises_in_main_data():
    _, payments, _ = simulate("today", SMALL)
    assert short_pct(payments, 10) > 50 > 10 > short_pct(payments, 11)


def test_scenario_everyone_holds_supercard():
    _, payments, _ = simulate("today", {**SMALL, "segments": {"supercard": 1.0}})
    assert short_pct(payments, 11) == 0 and short_pct(payments, 10) == 0


def test_scenario_flat_ten_paise_after_starter():
    cut = {**SMALL, "p_boost": 0.0, "p_zero": 0.0, "standard_high": 0.10}
    _, base, _ = simulate("today", SMALL)
    _, payments, _ = simulate("today", cut)
    assert short_pct(payments, 10) > short_pct(base, 10)
    assert short_pct(payments, 11) == 0  # the screen says Rs 0.10, and Rs 0.10 is what lands


def test_scenario_no_expiry_in_window():
    for world in ("today", "fix"):
        _, _, credits = simulate(world, {**SMALL, "expiry_days": 400})
        assert not any(c["status"] == "expired" for c in credits)


def test_credits_never_lost_or_double_counted():
    _, payments, credits = simulate("fix", SMALL)
    assert round(sum(p[6] for p in payments), 2) == round(sum(c["amount"] for c in credits), 2)
    assert {c["status"] for c in credits} <= {"live", "expired", "redeemed_bank", "redeemed_voucher"}


@pytest.mark.skipif(not os.environ.get("DATABASE_URL") and not (Path(__file__).parent.parent / ".env").exists(),
                    reason="needs DATABASE_URL (Neon)")
def test_every_query_runs_on_neon():
    generate()
    load()
    for name in queries():
        assert len(run(name)), f"{name} returned no rows"
    total = run("shortfall_by_state").iloc[-1]
    assert total["short_today_pct"] > total["short_with_screen_pct"]
