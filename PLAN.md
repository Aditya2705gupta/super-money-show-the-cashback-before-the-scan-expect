# Plan

## Who uses it
- **Customer:** a young everyday UPI payer who scans a merchant QR several times a week, chose super.money for
  "up to 5% cashback", and finds out the real amount (often ₹0.10 to ₹1) only after entering the UPI PIN.
- **Inside super.money:** the payments and rewards PM (owns the confirm screen and the rewards wallet), with growth
  and engagement (repeat payments) and customer experience ("why did I get less" is the first cashback question in
  the help bot).

## The one question
How many merchant payments end in a cashback surprise because the reward is shown only after paying, and how
much of that, and of the cashback that expires unused, goes away if the confirm screen shows the expected amount,
the redemption route and the expiry first?

## Data model (synthetic, fixed seed, `generate_dataset.py`)
- `users.csv`: user_id, signup_on, segment (`supercard`, `bank_select`, `voucher_only`), route (bank or voucher).
- `payments.csv`: one row per merchant payment, 1 Jan to 25 Dec 2026: amount, payment number, reward state
  (`starter`, `standard`, `capped`, `supercard`), reward received, what the customer is told today (up to 5%,
  or 3% on superCard), the range the new screen would show, and two flags: `short_today`, `short_fix`.
- `credits.csv`: one row per cashback credit: credited_on, expires_on (182 days, the app FAQ's 6 months), status
  (redeemed to bank, redeemed as voucher, expired, live), and whether the user's balance had reached the ₹10
  minimum 30 days before expiry.

Rules, calibrated to RESEARCH.md and the teardown: first 5 payments ₹2 to ₹7, then mostly ₹0.10 to ₹1 with an
occasional boost of up to 5% (reviews); superCard flat 3% (Play listing); ₹10 minimum to redeem and 6-month
expiry (app screens); bank route only for superCard holders and select users (Dec 2026 guide). The monthly
cap, boost share, segment shares and behaviour rates are my assumptions, labelled as such.

## Analysis
- **SQL** (`sql/queries.sql`): shortfall rate by reward state, today against the new screen; shortfall by
  amount band; cashback expiring unused per 1,000 users by route; wallet split as of 25 Dec; repeat payments per
  user per month after a first-week surprise against none; cashback cost per retained monthly payer.
- **Python** (`cashback.py`): runs the same simulation twice with the same seed, today and with the screen
  (surprises judged against the shown range, a 30-day expiry reminder, and a small drop in payments when the
  shown reward is tiny), and writes `app/cashback.json` for the prototype.

## Prototype screen
One phone in super.money's look. Customer view: scan → confirm screen with "You will get about ₹X cashback"
and its basis in one tap → receipt with expected against received → cashback wallet split into bank-redeemable,
voucher-only and expiring within 30 days. The amount is a real input and three sample customers change the
result. Today's flow sits behind a "Today's app" toggle. Team view: filter by customer group and amount band,
shortfall today against with the screen, expiry per 1,000 users with a reminder take-up slider, and "Check the
numbers".

## Three test scenarios (differ from the main data)
1. **Everyone holds superCard:** flat 3% means the shown amount is exact, so shortfalls with the screen are 0%.
2. **Rewards cut to ₹0.10 flat after the first 5:** shortfall today rises; with the screen it stays near 0,
   because the screen shows ₹0.10.
3. **No expiry (expiry set beyond the window):** expired cashback is ₹0 and the reminder saves nothing.

## Headline number
Share of merchant payments where the cashback was less than half of what the customer was told before paying:
today against with the screen (from `cashback.py`), plus ₹ expiring unused per 1,000 users.
