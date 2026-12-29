# db-backups

Backups of the PostgreSQL database behind **help me .ai** and the **study site**.

## What is here

| File | What it is |
|---|---|
| `helpmeai_db-2026-12-29.public.sql` | Full dump of the Render database `helpmeai_db` taken 29 December 2026: 17 tables, 442 rows, schemas `public` (help me .ai) and `study` (study site). Password columns are **redacted** in this copy. |

The database lives on Render's free plan. Render states on the dashboard: *"Your database will expire on December 30, 2026. The database will be deleted unless you upgrade to a paid compute plan."* This dump is the copy of the data kept before that happens.

## How to restore

Create an empty PostgreSQL database (version 18 or newer), then:

```bash
psql -d your_database -f helpmeai_db-2026-12-29.public.sql
```

Then point `DATABASE_URL` of the app at that database.

## What is redacted and why

`public.users.pass_hash` and `study.users.pw` are replaced with the text `REDACTED-IN-PUBLIC-COPY`, so that password hashes are not published in this public repository. Everything else is complete.

Consequence: accounts restored from this file cannot log in with their old passwords. Set new passwords (or sign the accounts up again) after restoring. The complete dump with the original hashes is kept privately, outside this repository.

## Tables in the dump

`public`: users (5), sources (11), messages (92), feedback_examples (17)
`study`: users (5), subjects (26), lessons (120), materials (11), msgs (18), qs (98), sets (20), rounds (8), checks (7), plans (2), hw (1), certs (1), learned (0)
