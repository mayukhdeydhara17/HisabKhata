# Digital Khata cloud migration notes

## Data safety decision

- `archive/khata_legacy.db` is a byte-for-byte copy of the original `khata.db`.
- The original root `khata.db` is retained in this development copy as well.
- The new cloud database must be created empty. Do not import either SQLite file.
- Keep both SQLite files out of Git and public deployment artifacts.

## Multi-shop model

- Supabase Auth handles registration, email verification and sessions.
- A database trigger creates one private shop and owner membership for each new Auth user.
- All ledger tables carry `shop_id` and use PostgreSQL Row Level Security (RLS).
- The browser must never choose an arbitrary shop identity. The backend derives the shop from the verified user membership.
- Geniffy spaces should use an immutable shop UUID plus customer UUID, not a display name.

## First database setup

1. Create a new Supabase project on the Free plan.
2. Open SQL Editor and run `supabase/migrations/001_initial_schema.sql`.
3. Enable email confirmation in Auth settings before public registration.
4. Configure the allowed site URL and redirect URLs after the frontend is deployed.
5. Keep the Supabase service-role key server-side only. Never place it in frontend JavaScript or commit it.

## Free-tier caveats

Free hosting is suitable for a prototype and low-volume pilot, not a reliability guarantee for financial records. Supabase Free currently has a 500 MB database allowance, no automatic backups, and may pause after a week of low activity. Render Free web services sleep after 15 minutes idle and have ephemeral local filesystems. Use the hosted Postgres database for all live records, export regular backups manually, and never rely on local SQLite in the hosted API.

Before inviting real shops, complete backend JWT verification, tenant-scoped queries, rate limiting, email confirmation, password reset, audit logging, and backup/restore testing.
