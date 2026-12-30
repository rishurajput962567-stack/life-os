# LIFE OS Beta Privacy Notice

**Last updated: 30 December 2026**

LIFE OS is an early beta personal workspace for goals, tasks, habits, workout logs, career skill records, journal reflections and manually entered finance records. This notice describes the current beta implementation. It is not a substitute for legal review or a complete privacy compliance assessment.

## Information the beta handles

When you create an account, LIFE OS receives your name, email address and password. The password is stored as an Argon2 password hash; the original password is not intentionally stored.

If you use the app, it stores the information you choose to enter, which may include:
- goals, descriptions, dimensions and target dates;
- tasks, priorities, due dates and completion status;
- habit names, frequencies and check-ins;
- journal reflection text and mood labels;
- manually entered income/expense amounts, categories, notes and dates.

Please do not enter bank credentials, payment-card details, government identification numbers, highly sensitive medical information or information about other people. Finance is a manual tracker and is not connected to a bank.

## How information is used

The app uses account information to authenticate you and associate your workspace data with your account. Your entries are used to display your dashboard, goals, tasks, habits, workout history, career skills, journal, finance budgets, savings goals and weekly review. The current goal planner uses curated templates; it does not send your goal text to a live AI model.

## Storage and service providers

The beta backend and database are hosted using Railway. The app communicates with its API over HTTPS. The interface loads fonts from Google Fonts. These providers may process technical connection data under their own terms and privacy practices.

The current beta does not advertise third-party analytics or bank integrations. Razorpay billing is not enabled for public paid checkout. If these services are introduced, this notice should be updated before activation.

## Security

Passwords are hashed with Argon2. Authenticated API requests use random session tokens; the server stores token hashes and sessions expire after 30 days. Data endpoints are scoped to the authenticated account. These controls reduce risk but do not guarantee that a service is completely secure.

## Your controls

Inside Account, you can:
- export a JSON copy of your LIFE OS data;
- permanently delete your account and associated goals, tasks, habits, workout logs, career skills, journal entries, budgets, savings goals and finance records.

Account deletion cannot be undone. Some technical records held by infrastructure providers may persist for limited operational or legal periods under their policies.

## Children

The beta is intended for adults. Do not create an account for a child under 18.

## Changes and contact

This notice may change as the product evolves. For privacy questions or to report a concern, use the project's public GitHub repository and open an issue: https://github.com/rishurajput962567-stack/life-os/issues

Do not post private journal entries, passwords, financial records or other sensitive personal data in a public GitHub issue.

## Before wider launch

Before a wider commercial release, the operator should obtain legal review, confirm the data-processing terms and locations of all providers, publish a verified business contact, establish retention and incident-response procedures, and test backup/restore and deletion workflows.
