# Big-Brotger — Olivia's Nightcap 🌙

A nightly digest for Olivia, delivered every night at 9pm Eastern. It covers three things:

1. **Tomorrow's Schedule** — pulled from Google Calendar.
2. **Michigan Wedding Venue Buzz** — trending venues/news, best-effort across Reddit,
   Google/news search, and any web chatter that references Facebook, Instagram, or TikTok.
3. **New for You This Week** — reality TV premieres, book-to-screen adaptations, and new
   romance book releases coming out in the next 7 days.

## How it actually runs

The live version of this digest runs as a scheduled **Routine** (`Olivia's Nightcap`,
cron `0 1 * * *` UTC = 9pm America/New_York) that fires into this Claude session every
night. Claude uses its connected Google Calendar and web search tools directly and posts
the digest as a chat message — no separate server or hosting required.

> **Daylight Saving heads-up:** the cron is pinned to `01:00 UTC`, which is 9pm during
> Eastern **Daylight** Time (roughly March–November). When clocks fall back to Eastern
> **Standard** Time in November, 9pm ET becomes `02:00 UTC` — ask Claude to update the
> trigger's cron expression at that point, or it'll fire an hour early.

The code in `src/olivias_nightcap/` is a **standalone reference implementation** of the
same logic, for anyone who wants to self-host the digest outside of Claude (e.g. as a
cron job hitting real APIs with their own credentials). It is not required for the live
Routine to work, and it has not been run against live API keys in this environment.

## Standalone script setup

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in your API keys
python -m olivias_nightcap.main
```

Required credentials (see `.env.example`):

- **Google Calendar**: OAuth client credentials + a stored token for calendar read access
  (`GOOGLE_CALENDAR_CREDENTIALS_FILE`, `GOOGLE_CALENDAR_TOKEN_FILE`).
- **TMDB** (`TMDB_API_KEY`): used for upcoming reality TV / adaptation show data.
- **Google Books** works without a key for basic queries; set `GOOGLE_BOOKS_API_KEY` to
  raise rate limits.
- Reddit search uses Reddit's public read-only JSON search endpoint — no key needed.

## Known limitation: Facebook / Instagram / TikTok

None of these platforms expose a public "trending topics" API for arbitrary search terms.
Meta and TikTok's official APIs are built for managing your *own* pages/content or paid
ad/insights access, not for scraping trends across the platform, and scraping their
public pages directly violates their Terms of Service. Because of that, `venue_trends.py`
does **not** attempt to log in or scrape those sites. Instead it does its best via:

- Reddit's public search API (genuinely trending, no auth needed).
- General web/news search for terms like `"wedding venue" Michigan site:instagram.com`
  or `TikTok viral wedding venue Michigan`, which surfaces public posts that have been
  indexed and discussed elsewhere, without touching those platforms directly.

If real Instagram/TikTok/Facebook trend data becomes important later, the right fix is
Meta's Graph API (requires a Business/Creator-linked app and review) or a licensed social
listening provider (e.g. Brandwatch, Sprout Social) — not scraping.

## Project layout

```
src/olivias_nightcap/
  calendar_source.py   # tomorrow's Google Calendar events
  venue_trends.py       # MI wedding venue buzz (Reddit + web search)
  entertainment.py      # upcoming TV shows + romance books
  digest.py             # formats everything into "Olivia's Nightcap"
  main.py                # CLI entrypoint, orchestrates the above
```
