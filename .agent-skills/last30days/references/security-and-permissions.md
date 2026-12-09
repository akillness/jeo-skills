# Security & Permissions

**What this skill does:**
- Sends search queries to ScrapeCreators API (`api.scrapecreators.com`) for TikTok and Instagram search. With SCRAPECREATORS_API_KEY set, Reddit queries also go there when the free path returns fewer than 5 items (one backfill per distinct query, window and subreddit set per run, roughly 10 calls at default depth), which spends credits; `LAST30DAYS_REDDIT_SC_MIN_ITEMS=0` limits that to empty runs (see also `LAST30DAYS_REDDIT_BACKEND`)
- Legacy: Sends search queries to OpenAI's Responses API (`api.openai.com`) for Reddit discovery (fallback if no SCRAPECREATORS_API_KEY)
- Sends search queries to X/Twitter via the official X API v2 (`api.x.com`, app-only bearer from `X_BEARER_TOKEN`, sent only in the Authorization header; the engine's default X path on a Grok Bot host next to xAI's API), optional user-provided `AUTH_TOKEN`/`CT0` env vars, explicit browser-cookie opt-in (`FROM_BROWSER` or setup consent), xAI's API (`api.x.ai`), Xquik's API (`xquik.com`), or the official X API v2 via xurl CLI (when installed and authenticated)
- Accepts host `.json` envelopes as untrusted input: `--x-posts` (posts from the host's X connector; rows validated, citation URLs rebuilt from post ids; no X backend is called) and `--reddit-threads` (thread URLs or ids only; the engine rehydrates each)
- Sends search queries, free and without auth, to Algolia HN Search (`hn.algolia.com`) and Polymarket Gamma (`gamma-api.polymarket.com`)
- dev.to API only on `--devto-tags`/`INCLUDE_SOURCES=devto`
- Person runs (`--employer`, `--linkedin`, `--email`) fetch the employer's public pages; with `DEEPLINE_API_KEY` they send the name, employer, and any supplied LinkedIn URL or email to Deepline (`code.deepline.com`), which spends credits
- Sends the topic text to Wikidata (`www.wikidata.org`, no key) when it looks like a company or person's name; when installed, `yahoo-finance-pp-cli` sends Yahoo Finance a ticker and, to confirm it, the company name; company runs send USPTO patent search (`ppubs.uspto.gov`, no key) the company name
- Runs `yt-dlp` locally for YouTube search and transcripts (no API key, public data)
- Sends TikTok/Instagram search, YouTube search backfill below the configured floor (default 3; `LAST30DAYS_YT_SC_MIN_ITEMS=0` means empty-only), and transcripts to ScrapeCreators (`api.scrapecreators.com`); keyed calls spend credits (10,000 free, then PAYG).
- Optionally sends search queries to Brave Search, Parallel AI, Perplexity (`api.perplexity.ai`), or OpenRouter APIs for web search / synthesis
- Fetches public Reddit thread data from `reddit.com` for engagement metrics
- Reads the `reddit_session` cookie only with its own consent (`REDDIT_BROWSER_CONSENT=true`), sending it only to `reddit.com`; never on Grok Bot, hosted or scheduled runs
- Stores research findings in local SQLite database (watchlist mode only)
- Saves research briefings as .md files to `LAST30DAYS_MEMORY_DIR` (defaults to `~/Documents/Last30Days`)
- Generates a local `index.html`, Atom `feed.xml`, and rendered brief pages from saved research on a library feed request
- Publishes the library, feed, and referenced briefs to `ht-ml.app` only after explicit opt-in; hosted pages are public unless the user chooses password protection
- Provides `--preflight` as an opt-in permission inspector (config source, planned writes, available sources); it does not read browser-cookie values, write files, or run live research. Do not run it as a required first-run step.

**What this skill does NOT do:**
- Does not post, like, or modify content on any platform
- Cookie reads require explicit consent. The sidecar requires `AGENTCOOKIE=on` or affirmative `BROWSER_CONSENT`. `--preflight` and `--diagnose` do not read browser-cookie values
- Does not use Codex ChatGPT auth as an OpenAI provider credential
- Does not share API keys between providers, except the TikTok legacy fallback: when `SCRAPECREATORS_API_KEY` is unset, `APIFY_API_TOKEN` is sent to ScrapeCreators (`get_tiktok_token` in `scripts/lib/env.py`)
- Does not log, cache, or write API keys to output files
- Endpoint destinations follow configured provider base URLs; `--preflight` reports active and ignored endpoint overrides without printing secrets
- Hacker News and Polymarket are always available (no API key or binary)
- TikTok and Instagram sources require SCRAPECREATORS_API_KEY (10,000 free calls, then PAYG); `LAST30DAYS_REDDIT_BACKEND=scrapecreators` makes it Reddit's primary path.
- Agent hosts invoke the slash-command skill contract; if `--agent` appears in the user's slash-command arguments, treat it as skill-level mode guidance, not a Python CLI flag.

**Bundled scripts:** `scripts/last30days.py` (main research engine), the search, enrichment, and rendering modules in its `lib` folder, and the vendored X search client in `lib/vendor/bird-search` (MIT licensed)

Review scripts before first use to verify behavior.
