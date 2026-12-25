-- Every query starts with "-- name: <query_name>". helpers.py runs them by name.
-- Postgres (Neon). helpers.py sets the search_path to this project's schema, so use bare table names.
-- Synthetic data from generate_dataset.py. A payment is "short" when the cashback is under half of what the
-- customer was told before paying (today: up to 5%, or 3% on superCard), or under the low end of the range
-- the new confirm screen would show.

-- name: shortfall_by_state
SELECT state,
       COUNT(*) AS payments,
       ROUND(AVG(amount)::numeric, 0) AS avg_amount,
       ROUND(AVG(told_today)::numeric, 2) AS avg_told_today,
       ROUND(AVG(reward)::numeric, 2) AS avg_received,
       ROUND(100.0 * AVG(short_today), 1) AS short_today_pct,
       ROUND(100.0 * AVG(short_fix), 1) AS short_with_screen_pct
FROM payments
GROUP BY ROLLUP (state)
ORDER BY state NULLS LAST;

-- name: shortfall_by_amount_band
WITH banded AS (
  SELECT CASE WHEN amount < 100 THEN '1: under 100'
              WHEN amount < 300 THEN '2: 100 to 299'
              WHEN amount < 1000 THEN '3: 300 to 999'
              ELSE '4: 1,000 or more' END AS amount_band, *
  FROM payments
)
SELECT amount_band, COUNT(*) AS payments,
       ROUND(SUM(told_today - reward)::numeric, 0) AS rupees_below_told,
       ROUND(100.0 * AVG(short_today), 1) AS short_today_pct,
       ROUND(100.0 * AVG(short_fix), 1) AS short_with_screen_pct
FROM banded
GROUP BY amount_band
ORDER BY amount_band;

-- name: expiry_per_1000_users
WITH per_route AS (
  SELECT u.route, COUNT(DISTINCT u.user_id) AS users,
         COALESCE(SUM(c.amount) FILTER (WHERE c.status = 'expired'), 0) AS expired,
         COALESCE(SUM(c.amount) FILTER (WHERE c.status = 'expired' AND c.reachable_at_reminder = 1), 0) AS expired_redeemable,
         COALESCE(SUM(c.amount), 0) AS credited
  FROM users u LEFT JOIN credits c USING (user_id)
  GROUP BY ROLLUP (u.route)
)
SELECT COALESCE(route, 'all') AS route, users,
       ROUND(credited::numeric, 0) AS credited,
       ROUND(expired::numeric, 0) AS expired,
       ROUND((1000.0 * expired / users)::numeric, 0) AS expired_per_1000_users,
       ROUND((100.0 * expired / NULLIF(credited, 0))::numeric, 1) AS expired_pct,
       ROUND((100.0 * expired_redeemable / NULLIF(expired, 0))::numeric, 1) AS redeemable_at_reminder_pct
FROM per_route
ORDER BY route;

-- name: wallet_split_25_dec
WITH live AS (
  SELECT c.user_id, u.segment, u.route, c.amount, c.expires_on::date AS expires_on
  FROM credits c JOIN users u USING (user_id)
  WHERE c.status = 'live'
), per_user AS (
  SELECT user_id, segment,
         SUM(amount) FILTER (WHERE route = 'bank') AS bank_redeemable,
         SUM(amount) FILTER (WHERE route = 'voucher') AS voucher_only,
         SUM(amount) FILTER (WHERE expires_on <= DATE '2026-12-25' + 30) AS expiring_30d,
         SUM(amount) AS balance
  FROM live GROUP BY user_id, segment
)
SELECT segment, COUNT(*) AS users_with_balance,
       ROUND(AVG(COALESCE(bank_redeemable, 0))::numeric, 2) AS avg_bank_redeemable,
       ROUND(AVG(COALESCE(voucher_only, 0))::numeric, 2) AS avg_voucher_only,
       ROUND(AVG(COALESCE(expiring_30d, 0))::numeric, 2) AS avg_expiring_30d,
       ROUND(100.0 * AVG((balance < 10)::int), 1) AS below_min_redeem_pct
FROM per_user
GROUP BY segment
ORDER BY segment;

-- name: repeat_after_early_surprise
WITH ranked AS (
  SELECT p.*, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY payment_id) AS rn,
         MIN(paid_on::date) OVER (PARTITION BY user_id) AS first_paid
  FROM payments p
), early AS (
  SELECT user_id, first_paid, AVG(short_today) AS early_short
  FROM ranked WHERE rn <= 10 GROUP BY user_id, first_paid HAVING COUNT(*) = 10
), later AS (
  SELECT e.user_id, e.early_short,
         COUNT(r.payment_id) FILTER (WHERE r.paid_on::date BETWEEN e.first_paid + 30 AND e.first_paid + 89) AS pays_day_30_89
  FROM early e JOIN ranked r USING (user_id)
  WHERE e.first_paid <= DATE '2026-12-25' - 90
  GROUP BY e.user_id, e.early_short
)
SELECT CASE WHEN early_short >= 0.5 THEN 'half or more of first 10 short' ELSE 'under half short' END AS early_experience,
       COUNT(*) AS users,
       ROUND(AVG(pays_day_30_89 / 2.0)::numeric, 1) AS payments_per_month_later,
       ROUND(100.0 * AVG((pays_day_30_89 > 0)::int), 1) AS still_paying_pct
FROM later
GROUP BY 1
ORDER BY 1;

-- name: cost_per_retained_payer
WITH monthly AS (
  SELECT date_trunc('month', paid_on::date)::date AS month, user_id, SUM(reward) AS cashback
  FROM payments GROUP BY 1, 2
), flagged AS (
  SELECT m.*, LAG(month) OVER (PARTITION BY user_id ORDER BY month) AS prev_month
  FROM monthly m
)
SELECT month,
       COUNT(*) AS payers,
       COUNT(*) FILTER (WHERE prev_month = (month - INTERVAL '1 month')::date) AS retained_payers,
       ROUND(SUM(cashback)::numeric, 0) AS cashback_paid,
       ROUND((SUM(cashback) / NULLIF(COUNT(*) FILTER (WHERE prev_month = (month - INTERVAL '1 month')::date), 0))::numeric, 2) AS cashback_per_retained_payer,
       SUM(COUNT(*)) OVER (ORDER BY month) AS running_payer_months
FROM flagged
GROUP BY month
ORDER BY month;
