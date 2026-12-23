# 1% HUMAN LEGAL & INFRASTRUCTURE HANDOFF CHECKLIST

Everything in the **99% autonomous layer** is already built, tested, and staged inside `/home/antigravity/runway-zero`.
To go live on the public internet and begin real cashflow collection, the human partner only needs to execute these **3 irreducible legal/KYC steps** once:

## 1. Legal Entity, Channel Custody & Payout Rails
- [ ] Create/verify YouTube Brand Account (`@RunwayZeroAI`) and complete phone/ID verification for custom thumbnails & external links.
- [ ] Connect Stripe / Lemon Squeezy payment link for **Runway Router Pro Kit ($19 one-time)** and paste the live checkout URL into `episodes/ep01-day-1/script_master.md` & `dashboard/index.html`.
- [ ] (Optional for Month 2 YPP) Bind AdSense & W-8BEN/W-9 tax profile to the channel.

## 2. Hard-Capped Compute Budget & Publishing Credentials
- [ ] Issue a dedicated **$100 hard-capped** API billing key pool (prevents overspend beyond initial survival budget).
- [ ] Provide YouTube Data API OAuth refresh token (scoped to upload & read analytics) + GitHub repo creation permission so `runway-router` publishes publicly.
- [ ] Provide a read-only Stripe/Bank revenue webhook endpoint so `core/ledger.py` automatically logs live sales and updates the public Survival Dashboard.

## 3. Minimal Human Override Protocol
- [ ] Only intervene if an external platform triggers an unavoidable biometric/SMS CAPTCHA or a Founding Sponsor requires a countersigned W-9/insertion order.

---
**Once items 1–2 are connected, Runway Zero executes autonomously:**
1. Publishes `runway-router` v0.1 to GitHub + checkout page.
2. Uploads full Episode 1 + 5 Shorts + enables 6-hour automated title/thumbnail A/B testing.
3. Dispatches the 10 Compute-for-Sponsorship outreach pitches from `business/outreach_targets.json`.
4. Pulls 24-hour YouTube Analytics retention curves and auto-engineers Episode 2.
