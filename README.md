# Fewer cashback surprises: show the expected reward, where it goes and when it expires before the UPI PIN

An independent project on **super.money**, built with public information by Aditya Gupta, B.Tech, NSUT.
It is not affiliated with or endorsed by super.money.

**Live prototype:** https://super-money-show-the-cashback-befor.vercel.app  ·  **Deck:** [report/report.pdf](report/report.pdf)

> Synthetic data, generated to match public facts. Findings are illustrative, not the company's real numbers.

## Problem

super.money's core loop is scan and pay at a shop for "up to 5% cashback" ([Play listing](https://play.google.com/store/apps/details?id=money.super.payments&hl=en_AU)).
The customer sees only that ceiling before the UPI PIN. The real amount, whether it can go to the bank or only
to vouchers, and the 6-month expiry show up after paying, inside Rewards or the help bot.

Cashback cuts are the main theme of the December 2026 reviews: smaller amounts, bank withdrawals replaced by
coupons, and cashback that expires ([StoreTally mirror of Play reviews](https://storetally.com/android/money.super.payments)).
A 20 Dec 2026 guide confirms bank redemption is now only for select users and superCard holders
([TalkTimeLoot](https://www.talktimeloot.com/2026/11/best-upi-cashback-apps-india.html)).

## The customer

A young everyday UPI payer. super.money says nearly 72% of its users are under 30 and open the app 40 to 50
times a month ([company release, Feb 2026](https://web.super.money/img/press-releases/super-money-top-3-globally-2025.pdf)).
They picked the app for real cashback. Their journey, from my walk through the app ([research/teardown.md](research/teardown.md)):

1. Home: "Get up to 5% cashback!" and an info sheet promising cashback "directly in your bank account".
2. Scanner: camera only. Nothing about this payment's reward. This is the last screen before money moves.
3. PIN, then the reward: ₹0.10 to ₹1 for most payments after the first five.
4. Rewards: a ₹10 minimum, "expires every 6 months", and an FAQ that says bank transfer *or* gift cards without
   saying which one applies.
5. Help bot: the first cashback question is "Why didn't I receive cashback, or why did I receive less?", and the
   answer is that the rate is "dynamically determined by our system at the time of your payment".

> "Advertises 5% cashback, but on my Rs 380 transaction I received only Rs 0.75 instead of Rs 19."
> Play review, 12 Dec 2026 ([StoreTally](https://storetally.com/android/money.super.payments))

> "SuperMoney was initially great, with good cashback offers. But cashback amounts have decreased significantly,
> and direct bank withdrawals have been discontinued." Play review, 14 Dec 2026 ([StoreTally](https://storetally.com/android/money.super.payments))

What hurts isn't only that the cashback fell. The customer finds out after paying, and a low number they
weren't warned about feels like a broken promise.

## Findings

From 64,327 synthetic merchant payments by 1,000 customers, 1 Jan to 25 Dec 2026 (`sql/queries.sql`, `cashback.py`):

1. **76.3% of payments got less than half of what the customer was told before paying.** With the expected range
   shown first, that falls to **4.1%**. The 4.1% left are payments that got ₹0 from a rule no screen can see ahead
   of time (`shortfall_by_state`).
2. **The gap is in later payments, not the first five.** After the first five payments, 93.6% fall short of
   "up to 5%". superCard payments are never short, because the card already states its flat 3%.
3. **Larger payments disappoint more.** 70.7% of payments under ₹100 fall short today, against 84.8% at ₹1,000 or
   more, because "up to 5%" grows with the amount and the real reward doesn't (`shortfall_by_amount_band`).
4. **Cashback expires mostly for voucher-only customers.** ₹8,113 expires unused per 1,000 voucher-only customers,
   11.9% of what they earned, against 0.9% for bank-route customers. 95.8% of that expiring cashback sat in a
   balance that had already reached the ₹10 minimum 30 days earlier, so a reminder could have saved it
   (`expiry_per_1000_users`).
5. **Customers who are surprised early pay less later.** Those with half or more of their first 10 payments short
   make 12.1 payments a month in days 30 to 89, against 13.8 for the rest (`repeat_after_early_surprise`). The
   generator builds this in as an assumption, and the groups differ (most of the second group hold superCard), so
   read it as the pattern to test, not proof.

## Recommendation

**Payments and rewards PM, with the rewards engineering team:** add one line to the merchant payment confirm
screen, "You will get about ₹X cashback on this payment", read from the same rule table that pays the reward,
with the route (bank or vouchers), the ₹10 minimum and the expiry one tap away. Repeat expected against received
on the receipt, with a one-line reason when they differ. Split the wallet into redeemable to bank, voucher only
and expiring within 30 days, each with its date, and send a reminder 30 days before an expiry.

Expected impact, simulated: payments short of what was told 76.3% → 4.1%; cashback expiring unused ₹7,411 →
₹4,461 per 1,000 customers. Test it with the A/B plan below before trusting the retention numbers.

## Product thinking

- **Why this first:** expectation-setting is one line on a screen that already exists. It doesn't need a new
  rewards programme or the old cashback back, and it targets the exact complaint in the December reviews.
- **Success metric:** reward-expectation match rate, the share of merchant payments where the cashback is at or
  above the low end of the range shown. Second: 30-day repeat merchant payment rate among customers shown the
  screen.
- **Guardrail:** merchant payments per active customer a week must not fall more than 2%. Help-bot chats on
  "why less cashback" should fall.
- **Smallest version:** the confirm-screen line only, for voucher-only customers after their first five payments.
  That's where 93.6% of payments fall short today. The receipt and wallet split come next.
- **Trade-off:** an honest "about ₹0.10" will lose some payments today. I assume 5% of payments where the screen
  shows under ₹1. Hiding it is what fills the reviews, and the simulation says the payers kept outweigh the
  payments lost (12.37 → 12.77 payments per active customer a month).
- **A/B plan:** 50/50 by customer, voucher-only customers first, 4 weeks (two redemption cycles and one
  month-end cap reset). Ship if the match rate is 90% or more, the repeat rate is no lower, and payments per
  customer fall 2% or less.
- **What it might do to retention and cost (simulated, assumption-heavy):** customers who paid in both October
  and November 512 → 680; November cashback per retained payer ₹29.48 → ₹25.69; total cashback paid up 9.3%,
  because more customers stay and redeem before expiry.
- **For the rest of the cluster:** any cashback-led UPI app has to cut reward costs without customers feeling
  misled. The rules table in `generate_dataset.py` and the copy are the only company-specific parts.

## SQL queries

| Query | Purpose | Rows |
|---|---|---|
| `shortfall_by_state` | Payments short of what was told, today against with the screen, by reward rule (with a total row) | 5 |
| `shortfall_by_amount_band` | The same by payment amount, plus rupees below what was told | 4 |
| `expiry_per_1000_users` | Cashback credited and expired unused by redemption route, per 1,000 customers | 3 |
| `wallet_split_25_dec` | Live balance on 25 Dec split into bank, voucher and expiring within 30 days, by group | 3 |
| `repeat_after_early_surprise` | Payments a month in days 30 to 89 after an early surprise or none (window functions) | 2 |
| `cost_per_retained_payer` | Monthly payers, payers retained from the month before (LAG), cashback per retained payer | 12 |

## Walkthrough

Open the prototype and tap **Guide me** (it starts by itself on a first visit).

1. Customer view, "With the fix", the regular voucher-only customer, ₹380. Tap **Tap to scan**.
2. The confirm screen says "You will get about ₹0.10 to ₹1.00 cashback on this payment", vouchers only, expires
   after 6 months. Tap **Why this amount** to see the rule, the route, the ₹10 minimum and what expires first.
   Change the amount or the sample customer on the left and the line recomputes. The new customer sees ₹2 to ₹7;
   the superCard holder sees the exact 3%.
3. Tap **Pay ₹380**. The receipt shows expected against received.
4. Tap **View cashback wallet**: one balance split into redeemable to bank, voucher only and expiring within
   30 days, with the first expiry date.
5. Switch to **Today's app** and pay again: only "Get up to 5% cashback", then "Cashback won" after the PIN.
6. Flip to the **super.money team view**. Filter by customer group and amount. The shortfall bars, the expiry
   per 1,000 customers and the metrics recompute. "Check the numbers" links each number to its SQL lines and CSV.

## Tested with

`tests/test_project.py`, 12 tests, all pass. The three scenarios from PLAN.md use data that differs from the
main sample:

1. **Everyone holds superCard:** 0% of payments short, today and with the screen, because 3% is exact.
2. **Rewards cut to ₹0.10 flat after the first five:** shortfall today rises above the main sample; with the
   screen it is 0%, because the screen says ₹0.10 and ₹0.10 is what lands.
3. **Expiry beyond the data window:** no credit expires, today or with the reminder.

Also: the reward rule gives ₹11.40 on ₹380 with superCard and ₹2 to ₹7 for a starter payment, cashback credited
always equals the sum of rewards paid (nothing lost or counted twice), and every query returns rows on Neon.

## How I used AI and how I checked it

Claude (an AI assistant) wrote the first drafts of the generator, the SQL, `cashback.py`, the prototype, the
deck and this README, working only from RESEARCH.md and my app walk-through. I checked:

- every reward rule against its source: the review quotes, the Play listing and the app screens in `report/screens/`
- that the SQL and Python agree: November cashback per retained payer is ₹29.48 from `cost_per_retained_payer` and
  from `cashback.py`
- the prototype in headless Chrome at desktop and phone widths, with the step-by-step guide walked end to end

One correction: the first runs assumed surprises drive people away so strongly that 78% of customers left within
the year, and December payers nearly doubled with the fix. That was not a claim I could defend, so I cut the
added daily churn from 1.0% to 0.3% and labelled every retention number as resting on it.

## Decisions

- **₹10 minimum, not ₹20.** A review mentions ₹20, but the app's own Rewards screen (27 Dec 2026) says
  "Min ₹10.0 to redeem". The screen is newer and first-hand.
- **"Short" means under half of what was told.** Today the customer is told "up to 5%" (3% on superCard), and the
  reviews show they read it as the amount they'll get. Half is a generous bar; with the screen, short means under
  the low end of the range shown.
- **A ₹30 monthly cap.** The help bot mentions a "Fair Usage Policy" cap without a number. ₹30 is my assumption.
- **Group shares (12% superCard, 8% bank-select, 80% vouchers only), 10% boost rate, 5% zero-reward rate and
  all behaviour rates are assumptions.** They are in one place, `RULES` and `FIX` in `generate_dataset.py`.
- **The receipt's reason for ₹0 ("the offer budget for this payment had run out") is my wording** for the
  "dynamically determined" case. The real reason should come from the rule engine.
- **Font: Figtree, bold, with a violet accent.** I had no web access to read super.money's CSS. The phone copies
  the app's look from the screens: violet cards, a lime chip, white tiles, five bottom tabs.
- **No logo file was provided,** so the phone's top bar shows "super.money" as text.
- **Merchant name "Corner Chai Stall" is made up.**

## Limitations

- Synthetic data: real shares, reward amounts and behaviour will differ. Only the rules come from public sources.
- The retention and cost effects rest on assumed rates (churn after a surprise, payments lost to a tiny shown
  reward, redemption after a reminder). The A/B test is what would measure them.
- The ₹0 payments the screen can't predict are modelled as a flat 5%; the real rule engine may be more or less
  predictable.
- The walk-through used a new account with no payments, so I saw no real receipt or credited cashback. That part
  of the journey comes from the reviews and the FAQ screens.
- The bill screen (the strongest evidence that the app knows the amount and still shows no ₹ reward) is not in
  the deck, because it shows personal details.

## Reproduce

Needs a Postgres connection string in `.env` as `DATABASE_URL` (a free Neon database works).

```bash
pip install -r requirements.txt
python generate_dataset.py      # writes data/*.csv (fixed seed)
python helpers.py               # loads the CSVs into Postgres and runs every query in sql/queries.sql
python cashback.py              # runs today and with-the-fix, writes app/cashback.json, prints the headline
python -m pytest -q
```
