"""Best-effort 'trending Michigan wedding venue' search.

There is no public trending-topics API for Facebook, Instagram, or TikTok — their
official APIs cover managing your own content or paid analytics, not searching public
trends, and scraping their sites directly violates their Terms of Service. So instead of
pretending to pull "live Instagram/TikTok trends," this module leans on sources that
genuinely are public and searchable:

  - Reddit's read-only JSON search endpoint (no auth required).
  - Generic web search queries that surface public posts *about* those platforms
    (e.g. "wedding venue Michigan" TikTok viral), via whatever search backend you plug in.

Swap `web_search_fn` for whatever search tool you have available (a SERP API, Bing
Search API, etc.) — this module only defines the query shape and result parsing for
Reddit, plus a thin wrapper for a pluggable web search function.
"""
from typing import Callable, Optional

import requests

REDDIT_SEARCH_URL = "https://www.reddit.com/search.json"
SUBREDDITS = ["weddingplanning", "Michigan", "WeddingVenues"]


def search_reddit(query: str, limit: int = 10) -> list[dict]:
    """Searches Reddit's public JSON endpoint for recent, relevant posts."""
    headers = {"User-Agent": "olivias-nightcap/1.0"}
    params = {"q": query, "sort": "new", "limit": limit, "restrict_sr": False}
    resp = requests.get(REDDIT_SEARCH_URL, headers=headers, params=params, timeout=10)
    resp.raise_for_status()
    posts = resp.json().get("data", {}).get("children", [])
    return [
        {
            "title": p["data"].get("title"),
            "subreddit": p["data"].get("subreddit"),
            "url": "https://reddit.com" + p["data"].get("permalink", ""),
            "score": p["data"].get("score", 0),
        }
        for p in posts
    ]


def gather_michigan_wedding_venue_buzz(
    web_search_fn: Optional[Callable[[str], list[dict]]] = None,
) -> dict:
    """Returns {"reddit": [...], "web": [...]} of Michigan wedding venue chatter.

    `web_search_fn` should accept a query string and return a list of
    {"title": ..., "url": ..., "snippet": ...} results. Pass in a general web
    search tool (e.g. a SERP API client) — this module doesn't ship one, since
    that choice depends on what search API you already have access to.
    """
    reddit_results: list[dict] = []
    for query in ["Michigan wedding venue", "best wedding venue Michigan 2026"]:
        reddit_results.extend(search_reddit(query))

    web_results: list[dict] = []
    if web_search_fn is not None:
        queries = [
            'Michigan wedding venue viral TikTok',
            'Michigan wedding venue Instagram trending',
            '"wedding venue" Michigan new opening 2026',
        ]
        for query in queries:
            web_results.extend(web_search_fn(query))

    return {"reddit": reddit_results, "web": web_results}
