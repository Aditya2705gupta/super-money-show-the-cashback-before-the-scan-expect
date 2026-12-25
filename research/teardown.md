# super.money app teardown

Walked on Aditya's Android phone, 27 Dec 2026 (about 02:03–02:11 IST), app `money.super.payments`, already
logged in. The account has made no payments yet (empty History, ₹0.00 lifetime cashback), so every screen is what
a **new user** sees before their first scan. Browse only: nothing was paid, applied for, consented to or changed.
No other super.money app is installed on the phone (splitStore, superFD and superCard live inside the main app),
so there are no companion-app funnels.

Taps and seconds are estimates for a first-time customer reading the screen, counted from the home screen.

## Features found

Bottom tabs: **UPI** (home), **Card**, **Loans**, **Rewards**, **History**.

- **UPI home:** Tap to scan (QR), "Get up to 5% cashback!" with an info sheet, Pay anyone, Check balance, To mobile
  number (tagged "Cashback"), To self & bank a/c, Recharges & bills ("Zero fee"), Tuition & other fees ("Fee 0.99%"),
  SuprCash loan tile ("Get ₹10 lakh"), Complete your profile (superBeats payment tone, UPI Lite), superFD (8.75%),
  flights, "Free gift for your friends" (₹21), UPI safety video, UPI ID chip.
- **Top bar:** profile, "Earn ₹700" (referrals), Rewards shortcut, bell (4 "Pending requests").
- **Card:** superCard carousel: Axis Bank (3% on superUPI), Utkarsh Bank (1% on all spends), Kotak; Apply now leads
  to an eligibility form.
- **Loans:** superLoans: "₹15 lakh is reserved for you", PAN name plus consent, "Unlock offer now".
- **Rewards:** lifetime / redeemed-or-expired / redeemable cashback, "Min ₹10.0 to redeem", Coupons, "Get extra
  cashback of ₹6000" (opens superCard), More rewards (referrals, ₹21 gift, splitStore), Offer of the day, Cashback
  history with "expires every 6 months" and an FAQ.
- **History:** payment search and filter, download, Rewards history.
- **Profile:** name, UPI ID, linked bank, credit score, UPI options, superBeats, Help and feedback, superAgents,
  About, App settings, MyUPI.
- **Help:** a menu-driven chatbot (Transactions, UPI, superCard, Bills, Tuition, Rewards, Gold, Loans, splitStore,
  Privacy, Others) and View tickets. No phone number or email is shown.

## Funnels

| Funnel | Step | Screen file | Taps | Seconds (est.) | What slowed or confused a customer here |
|---|---|---|---|---|---|
| App open | Launch | 01_home_popup.png | 0 | 5 | A full-screen "Send ₹1 and get up to ₹100" popup covers home before you can scan. |
| App open | Home | 02_home.png | 1 | 5 | Six offers fight for attention (Earn ₹700, ₹100, 5%, ₹10 lakh, Zero fee, Fee 0.99%); the scan button is clear. |
| **Scan and pay (idea)** | "Up to 5% cashback" info | 03_scan_cashback_info.png | 2 | 15 | Promises "cashback directly in your bank account" and "no coins, no scratch cards". It gives no typical amount, and no cap, expiry or redemption route. |
| Scan and pay | "read T&C" link | 04_scan_cashback_tnc.png | 3 | 20 | Opens the generic legal Terms of Use (with a raw `<LINK OF PRIVACY POLICY>` placeholder), not the cashback rules. |
| Scan and pay | Scanner | 05_scan_camera.png | 2 | 5 | Camera only. Nothing about what this payment will earn. This is the last screen before money moves. |
| Scan and pay | Bill amount known, no reward shown | 37_bills_plans.png | 4 | 10 | The amount (₹1414.82) is on screen and the reward is still "up to 5%". The app knows the amount but shows no ₹ figure. (Personal, raw only.) |
| Pay a contact | Pay anyone | 06_pay_anyone.png | 2 | 10 | "Pay friends & get guaranteed cashback" banner can't be tapped and gives no amount. (Contacts, raw only.) |
| Rewards | Rewards tab | 09_rewards_home.png | 3 | 10 | Lifetime ₹0.00, "Min ₹10.0 to redeem", "Redeemed/expired" lumped into one line; expiry sits at the bottom. |
| Rewards | Interstitial | 08_history_rewards.png | 2 | 4 | A second popup (Refer & earn ₹100) on entry. |
| Rewards | Expiry FAQ | 10_rewards_expiry_info.png | 4 | 10 | Six collapsed questions; you have to open each one. |
| Rewards | "What is cashback expiry?" | 11_rewards_faq_expiry.png | 5 | 15 | Cashback goes to a "super.money wallet" and expires in 6 months, which contradicts "directly in your bank account" on home. |
| Rewards | "How can I use my cashback?" | 12_rewards_faq_use.png | 6 | 15 | Lists bank transfer or gift cards but never says which one this user gets. |
| Rewards | Reversal / which is expiring | 13_rewards_faq_reversed.png, 14_rewards_faq_which_expiring.png | 8 | 25 | Expiry is pull-only: "go to Rewards and view your breakdown". There is no reminder on home or at payment. |
| Rewards | Coupons | 33_rewards_coupons.png | 4 | 4 | "Make a UPI payment to earn your first gift box", a gimmick the home sheet says doesn't exist. |
| Rewards | Offers (View all) | 34_rewards_view_all.png | 4 | 8 | The rewards hub leads with a loan (₹250 on disbursal), not with payment cashback. |
| Rewards | "Get extra cashback of ₹6000" | 15_rewards_extra_6000.png, 32_card_utkarsh.png | 4 | 10 | Opens a credit-card sales page. The ₹6000 is never explained, and the Axis card says 3% while Utkarsh says 1%. |
| History | Payment history | 07_history_list.png | 1 | 4 | Empty state is clear ("Start spending to earn cashback"). |
| Offers | Send ₹1 Learn more | 38_offer_send1_learn_more.png | 2 | 10 | "Up to ₹100" with no typical amount; "48 hours only, don't miss out" urgency. |
| Offers | Notifications | 24_notifications.png | 2 | 10 | Red badge "4" plus "Needs attention" are all promos. The loan offer is "valid till 27th Dec" here and "Ends 28 Dec" on Loans. |
| Referral | Earn ₹700 | 23_earn700.png | 2 | 15 | ₹500 of the ₹700 needs a friend to take superCard Pro. "4 friends = ₹100" here, but "₹100 per friend" in the Rewards popup and ₹500 on Tuition. (Contacts, raw only.) |
| superCard (sign-up/KYC) | Card page | 15_rewards_extra_6000.png, 16_card_scroll.png | 2 | 15 | "Lifetime free, limited offer", and "FD-backed" is absent from the Axis page. |
| superCard | Apply: eligibility form | 17_card_apply_step1.png | 3 | 30 | DOB, income, pincode plus credit-bureau consent before any approval odds or FD amount are shown. **Worst step of this funnel.** |
| superCard | Exit modal | 18_card_exit_modal.png | 4 | 8 | "Such exciting offers, must stay": guilt-wording to stop you leaving. The tile says "Unlimited 1%" over a "0.5%" icon. |
| superLoans | Loans tab | 19_loans_home.png | 1 | 15 | "₹15 lakh is reserved for you" (home tile says ₹10 lakh). No rate, tenure or EMI before PAN name plus consent. **Worst step of this funnel.** |
| superLoans | Consent text | 20_loans_consent.png | 2 | 60 | About 300 words of consent: data shared with partners for tele-calling, SMS and WhatsApp, plus a credit pull. |
| Bills | Recharges & bills | 35_bills_home.png | 2 | 8 | "Get up to 5% cashback" over a list that includes Credit card bill, which the home sheet says earns no cashback. |
| Bills | Mobile prepaid | 36_bills_prepaid.png | 3 | 8 | "Assured cashback" with no amount. (Contacts, raw only.) |
| Bills | Bill sheet | 37_bills_plans.png | 4 | 10 | Exact amount shown, expected reward not shown; "Pay bill now" is the next tap. |
| Tuition | Tuition & fees | 39_tuition_home.png | 2 | 10 | 0.99% fee and "Refer & win ₹500" lead; next tap is Proceed to pay. |
| Account | Profile | 25_profile.png, 26_profile_settings.png | 2 | 10 | Clean list. A red "Complete your profile" dot adds pressure. (Personal, raw only.) |
| Help | Help home | 27_help_home.png | 4 | 10 | Bot menu only. No call or email option is visible. |
| Help | Rewards → Cashback | 28_help_rewards_bot.png, 29_help_cashback_bot.png | 6 | 15 | The first cashback question is "Why didn't I receive cashback, or why did I receive less?" |
| Help | Less cashback answer | 30_help_less_cashback_answer.png | 7 | 25 | "The exact percentage is dynamically determined by our system at the time of your payment." P2P is excluded, against the "Cashback" tag on To Mobile Number. |
| Help | Limits answer | 31_help_cashback_limits.png | 9 | 25 | A "Fair Usage Policy" cap and "temporarily frozen" rewards. Neither the cap nor the period is stated anywhere. |
| Home (rest) | Scroll | 21_home_scroll1.png, 22_home_scroll2.png | 2 | 10 | superFD, flights, ₹21 gift, safety video; long feed below the fold. (22 shows UPI ID, raw only.) |

## Where customers drop

- **Scan and pay:** the scanner (05): the last screen before paying says nothing about the reward. The customer
  pays blind, then finds out afterwards (₹0.10 against the 5% they expected, per RESEARCH.md reviews).
- **Rewards and redemption:** "What is cashback expiry?" (11): cashback turns out to be wallet money that expires in
  6 months with a ₹10 minimum, not the bank credit promised on home.
- **Pay a contact:** Pay anyone (06): "guaranteed cashback" for friends, while Help says P2P earns none.
- **Bills:** the bill sheet (37): the amount is known and the reward still isn't shown.
- **superCard:** the eligibility form (17): personal data and bureau consent before any approval odds or FD amount.
- **superLoans:** the Loans tab (19): PAN plus a 300-word consent before any rate or EMI.
- **Referral:** Earn ₹700 (23): the headline needs a friend's credit card for ₹500 of it.
- **Help:** the limits answer (31): an unstated cap and "frozen" rewards, with only a bot to ask.

## Friction points

1. **The reward is unknown until after you pay.** 02_home.png, 03_scan_cashback_info.png, 05_scan_camera.png,
   30_help_less_cashback_answer.png. Home says "up to 5%", the scanner says nothing, and Help admits the rate is
   "dynamically determined at the time of your payment". Even on the bill sheet (37, raw only), with ₹1414.82
   known, no ₹ figure appears. The customer has to trust "up to 5%" and gets the real figure only after the UPI PIN,
   which is how a ₹19 expectation becomes ₹0.75.
2. **Where the money goes contradicts itself.** 03_scan_cashback_info.png against 11_rewards_faq_expiry.png and
   12_rewards_faq_use.png. Home says "directly in your bank account", the FAQ says "super.money wallet", 6-month expiry, bank
   transfer *or* gift cards, and Coupons (33) talks about a "gift box". The customer can't tell which route applies
   to them until they try to redeem.
3. **Caps and expiry are hidden three or more taps deep.** 09_rewards_home.png, 11_rewards_faq_expiry.png,
   31_help_cashback_limits.png. The ₹10 minimum, the 6-month expiry and a "Fair Usage Policy" cap with "frozen"
   rewards only show up inside Rewards or the help bot. None of them appear where the customer decides to pay.
4. **Offers contradict each other.** 02_home.png ("To Mobile Number: Cashback"), 30 (P2P excluded),
   35_bills_home.png (5% on a list with Credit card bill) against 03 (no cashback on credit card bills), 19 (₹15 lakh)
   against home (₹10 lakh), 24 (offer ends 27 Dec) against 19 (ends 28 Dec), referral ₹100/₹500/₹700. Each mismatch is a
   reason to doubt the headline number.
5. **Rewards are used as a door to credit.** 15_rewards_extra_6000.png, 34_rewards_view_all.png,
   18_card_exit_modal.png. "Extra cashback ₹6000" and the Offer of the day lead to a card or a loan, and leaving
   the card form triggers "must stay". A customer who came to check their cashback gets a sales pitch.

## What the app does well

- Scan-to-pay sits one tap from launch with a large target, and the scanner opens fast and clean.
- The cashback FAQ is honest once found: plain answers on expiry, reversal and how to track what is expiring. The
  help bot answers the most common complaint ("why less cashback?") directly.
- Empty states (History, Coupons) say what will appear and how to get it, and the Rewards card shows lifetime,
  redeemed/expired and redeemable as separate numbers.

## Privacy

Every saved screen was checked. These show personal details and stay only in `research/screens/` (never
committed): 06_pay_anyone (contacts), 22_home_scroll2 (UPI ID with phone number), 23_earn700 (contacts), 25_profile (name, UPI ID, bank), 26_profile_settings (bank card edge),
36_bills_prepaid (name, number, contacts), 37_bills_plans (name, number, bill amount and dates).

The deck may use the 16 screens copied to `report/screens/`: 02, 03, 05, 09, 11, 12, 15, 17, 18, 19, 24, 30, 31,
33, 35, 38. Image-editing tools (Python/Pillow, sips) could not be run in this unattended session, so instead of
cropping, only screens with **no** personal content were copied, unchanged. Each was read on capture and holds no
name, phone number, contact, UPI ID, bank, address, order or payment method. The only extra content is the phone's
status bar (time, battery, generic app icons). The bill sheet (37), the strongest evidence for the idea, was **not**
copied because it shows Aditya's name and number. Before the deck uses it, crop or cover the name/number blocks
(about y 340–490 and 1310–1460 on the 1080×2392 original), or recreate the screen in the phone mock.

Personal details removed: yes
