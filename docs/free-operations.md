# Free operating and launch checklist

This guide keeps routine LIFE OS operations on free tooling where possible. Free tiers have limits and can change; do not assume a free tier provides durable backups, a service-level guarantee, or unlimited usage.

## Free checks already automated

- GitHub Actions runs the API regression suite on relevant changes.
- CodeQL performs Python security analysis.
- Dependabot checks Python and GitHub Actions dependencies.
- The `free uptime checks` workflow checks the public API health payload and frontend HTTP response every 15 minutes, and can be run manually from the Actions tab.

A successful HTTP check is not a substitute for browser-based end-to-end testing. The frontend check confirms that the host responds, not that every interactive Streamlit workflow works.

## Manual PostgreSQL backup without a paid backup product

1. Install the Railway CLI and PostgreSQL client tools on a trusted computer.
2. Authenticate to Railway and link the existing LIFE OS project/environment.
3. Open a shell to the existing Postgres service using the Railway CLI. Do not paste the database URL or password into chat, tickets, screenshots, or Git.
4. Run `pg_dump` in custom format and write the backup to an encrypted local folder, for example:
   ```bash
   pg_dump --format=custom --no-owner --no-acl "$DATABASE_URL" --file "life-os-$(date +%F).dump"
   ```
5. Verify the file exists and record its size. Keep at least one encrypted copy outside the running Railway service.
6. Test restore only into a disposable database, never over production:
   ```bash
   createdb life_os_restore_test
   pg_restore --no-owner --no-acl --dbname life_os_restore_test life-os-YYYY-MM-DD.dump
   ```
7. Remove the disposable database after verifying expected tables and row counts.

This is a manual process. It does not create scheduled backups or prove a restore until an operator actually performs the steps. Check Railway's current plan and data-retention terms before relying on platform backups.

## Email and password recovery

Do not claim email verification or password reset is active until an email provider is configured and the complete token-expiry, single-use, abuse-rate-limit and delivery flow has been tested. Never store SMTP/API credentials in source control. Use provider environment variables or a secret manager. If no free provider quota is available, leave recovery disabled rather than offering an insecure reset mechanism.

## Billing

Keep billing disabled until Razorpay test-mode keys, plan IDs and webhook secret are set as Railway service variables and test payments/webhooks have passed. Never commit payment secrets. Do not enable live payments just to test the UI.

## Launch gates

- Complete browser checks for registration, login/logout, each CRUD path in Mind/Body/Career/Finance, data export and account deletion.
- Confirm user A cannot read or mutate user B's data.
- Complete a real backup and disposable restore drill.
- Verify production security headers and HTTPS behavior.
- Configure email recovery and test its abuse protections, or clearly disclose that recovery is not available.
- Test billing in Razorpay test mode, or launch without paid plans.
- Publish privacy/support contact and clear data-retention terms.
- Recruit a small opt-in beta cohort and fix issues before broad promotion.

## Keep costs at zero

Prefer GitHub Actions, CodeQL, Dependabot, local test tools and organic beta outreach. Do not add paid monitoring, ads, AI APIs, email providers or payment plans without an explicit budget decision. Free quotas and provider policies can change.
