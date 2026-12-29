# NigerisNewsAgent

A Python-first foundation for a private Nigerian news intelligence and editorial assistant. The initial goal is a daily 8 AM WAT briefing, with developing-story alerts and human review before publication.

## Run locally

Install Python 3.11 or newer. From this folder, in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m app
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The current command displays the briefing settings and seven primary outlets. It does not collect news or send messages yet. No third-party Python packages are required for this checkpoint.

## Configuration

`NEWS_TIMEZONE` and `BRIEFING_HOUR` can be set in the process environment. The connection-check command below reads simple `KEY=value` entries from `.env`. Existing process settings take precedence. Keep actual credentials out of source control.

## Check Supabase and Telegram

Create a Supabase project and a Telegram bot using BotFather. Copy `.env.example` to `.env` and fill in the Supabase project URL, its publishable or anon key, and the bot token. Do not paste credentials into chat.

```powershell
Copy-Item .env.example .env
# Edit .env locally, then run
.\.venv\Scripts\python.exe -m app.connections
```

The check requests Supabase Auth settings and Telegram bot identity. It sends no Telegram messages and creates no database tables. A successful check confirms endpoint access only. It does not confirm that the archive is ready.

## Create the archive

In the matching Supabase project, open SQL Editor and create a new query. Copy the contents of `supabase/migrations/001_news_archive.sql` into it and run it once. Then run `supabase/verify_archive.sql` in a new query to see the tables and seven source records.

The migration creates a separate `newsroom` schema. The current connection check does not read or write these tables. Application persistence still needs to be implemented and tested. Do not rerun the initial migration after it succeeds.

## Preview the Vanguard collector

```powershell
.\.venv\Scripts\python.exe -m app.collectors.vanguard
```

The preview reads RSS metadata, selects up to two reports from the previous 24 hours and prints JSON. It does not yet determine whether reports concern Nigeria, store records or send alerts. Vanguard returned HTTP 403 during the initial live check, so collection is currently unverified. Do not bypass access restrictions.

## Preview the Punch collector

```powershell
.\.venv\Scripts\python.exe -m app.collectors.punch
```

This uses the latest-news feed listed on the [Punch RSS page](https://rss.punchng.com/). It shares the same preview limitations as the Vanguard collector.

## Import Punch metadata

The current Data API connection cannot access the separate `newsroom` schema. Export an import for the Supabase SQL Editor with

```powershell
.\.venv\Scripts\python.exe -m app.collectors.punch_import --output supabase/imports/punch_latest.sql
```

Copy the generated SQL into a new SQL Editor query and run it. Re-importing the same URL updates its title and publication time without creating a duplicate. The import uses the existing Punch source record. This is a manual import until application database access is available.

## Roadmap

1. Foundation — local Python setup, configuration and source registry. Next connect Supabase and Telegram using your own accounts.
2. Collection — validate permitted feeds and collect eligible reports, starting with Vanguard.
3. Processing — normalize timestamps, classify and group related reports.
4. Intelligence — research claims, record evidence and rank stories.
5. Editorial — prepare original drafts for human review.
6. Delivery — daily briefings, breaking alerts and Telegram interactions.
7. Archive and dashboard — persistent records, corrections and a private interface.

See `docs/PRD.md` and `docs/TECHNICAL_ARCHITECTURE.md` for the working scope. Free-tier costs and scheduling reliability require validation before deployment.
