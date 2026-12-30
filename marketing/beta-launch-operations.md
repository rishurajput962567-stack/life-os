# LIFE OS — Beta launch operations

This is the practical operating checklist for the first public beta. The app is live, but this checklist must be completed with real testers before calling the product launch-ready.

## Public beta details

- Product: LIFE OS
- Audience: Indian college students and early-career builders
- App: https://life-os-production-fa7393c1.up.railway.app
- Beta offer: free access while the product is being tested
- Current product truth: planner uses curated templates, not a live AI model; finance entries are manual and there is no bank connection; paid plans are not enabled.

## Tester onboarding checklist

Ask each tester to:
1. Create their own account using an email they control and a unique password.
2. Open Mind, Body, Career and Finance.
3. Create one goal in any dimension.
4. Add one task and mark it complete.
5. Create one habit and record a check-in.
6. Open Weekly Review and report anything confusing.

Never ask testers to share passwords, journal entries, health details or actual financial records. Use dummy data for demos.

## Feedback questions

Collect answers in a form or a direct conversation:
1. What were you trying to organise before trying LIFE OS?
2. Which dimension did you use first: Mind, Body, Career or Finance?
3. Were you able to create a goal and a task without help? (Yes / No)
4. What was confusing or broken? (Paragraph)
5. What would make you return tomorrow? (Paragraph)
6. Would you recommend this beta to a friend? (Yes / Maybe / No)
7. May the founder contact you about this feedback? (Yes / No)

Do not collect passwords, payment details, government IDs, medical information or real bank details.

## Daily founder scoreboard

Record these numbers once per day. Use aggregate counts; do not export or expose private user content.

| Metric | Definition |
|---|---|
| Visitors | Unique landing-page visitors, if analytics are configured |
| Signups | New accounts created |
| Activation | New accounts that create at least one goal and one task |
| First value | Accounts that complete a task or habit check-in |
| D3 return | Activated users who return on or after day 3 |
| Feedback | Number of useful feedback submissions |
| Critical bugs | Issues that block signup, login or saving data |

Do not invent visitor or signup counts when analytics are unavailable. A blank metric is better than a guessed metric.

## Release gates

### Gate A — invite-only beta
- [ ] Founder completes a full signup/login/logout test with a test account.
- [ ] A test account can create, update and delete its own goal/task/habit.
- [ ] Another test account cannot read the first account's private data.
- [ ] Account export and deletion are tested with disposable accounts.
- [ ] Mobile viewport is checked on a real phone.
- [ ] Privacy notice and contact/support route are visible and accurate.
- [ ] At least 5 real testers complete onboarding.

### Gate B — wider free beta
- [ ] No unresolved critical data-loss or authentication bugs.
- [ ] At least 10 testers complete the core goal-to-action flow.
- [ ] Top 3 usability problems are fixed.
- [ ] Backup and recovery plan is documented and tested.
- [ ] Email verification / password recovery approach is decided.
- [ ] Basic analytics and consent are configured before measuring conversion.

### Gate C — paid launch
- [ ] Paid features are implemented and access-controlled.
- [ ] Razorpay test checkout, signature verification, webhook and cancellation are tested.
- [ ] Refund, pricing, terms and support policies are published.
- [ ] Database backups and restore test are available.
- [ ] Security review is complete.
- [ ] Pricing claims match the working product.

Do not enable paid billing or run paid ads before the relevant gates pass.

## Organic acquisition rules

- Start with 5 people who already know the founder and have agreed to test.
- Ask community moderators for permission before posting.
- Do not scrape member lists, mass-DM, buy fake reviews or promise outcomes.
- Share the public beta link only with an honest explanation of current limitations.
- Ask happy testers to refer one person; do not pressure them.

## Current known launch blockers

- No live AI planner integration.
- No email verification or password reset provider configured.
- Paid billing is disabled and paid feature entitlements are not ready.
- Railway workspace does not currently support the requested automated database backup/PITR feature.
- Mobile real-device QA and a full founder-led end-to-end account test still need completion.
- No confirmed external social publishing account is connected; posts have not been published by automation.

## Definition of ready

The app can be shown as an early free beta now. It should not be described as a fully production-hardened paid SaaS until Gate B and Gate C are complete.
