"""New reality TV / book-adaptation shows and romance book releases in the next 7 days."""
import datetime

import requests

TMDB_BASE_URL = "https://api.themoviedb.org/3"
GOOGLE_BOOKS_URL = "https://www.googleapis.com/books/v1/volumes"

# TMDB genre id for "Reality" TV
TMDB_REALITY_GENRE_ID = 10764


def upcoming_reality_and_adaptation_shows(tmdb_api_key: str, days_ahead: int = 7) -> list[dict]:
    """TV shows airing/premiering in the next `days_ahead` days: reality shows, plus any
    show whose overview mentions it's based on a book/novel (book-to-screen adaptation).
    """
    today = datetime.date.today()
    end_date = today + datetime.timedelta(days=days_ahead)

    resp = requests.get(
        f"{TMDB_BASE_URL}/tv/on_the_air",
        params={"api_key": tmdb_api_key, "air_date.gte": today, "air_date.lte": end_date},
        timeout=10,
    )
    resp.raise_for_status()
    results = resp.json().get("results", [])

    shows = []
    for show in results:
        is_reality = TMDB_REALITY_GENRE_ID in show.get("genre_ids", [])
        overview = (show.get("overview") or "").lower()
        is_adaptation = any(
            keyword in overview for keyword in ["based on the novel", "based on the book", "adapted from"]
        )
        if is_reality or is_adaptation:
            shows.append(
                {
                    "name": show.get("name"),
                    "first_air_date": show.get("first_air_date"),
                    "overview": show.get("overview"),
                    "kind": "reality" if is_reality else "adaptation",
                }
            )
    return shows


def upcoming_romance_books(days_ahead: int = 7, max_results: int = 10) -> list[dict]:
    """Recently-listed romance books, newest first, as a proxy for 'coming out soon'.

    Google Books doesn't support filtering by exact future release date, so this
    queries for newest romance listings and lets the caller filter by `publishedDate`.
    """
    today = datetime.date.today()
    cutoff = today - datetime.timedelta(days=days_ahead)

    resp = requests.get(
        GOOGLE_BOOKS_URL,
        params={
            "q": "subject:romance",
            "orderBy": "newest",
            "maxResults": max_results,
        },
        timeout=10,
    )
    resp.raise_for_status()
    items = resp.json().get("items", [])

    books = []
    for item in items:
        info = item.get("volumeInfo", {})
        published = info.get("publishedDate", "")
        try:
            pub_date = datetime.date.fromisoformat(published[:10])
        except ValueError:
            continue
        if pub_date >= cutoff:
            books.append(
                {
                    "title": info.get("title"),
                    "authors": info.get("authors", []),
                    "publishedDate": published,
                    "description": info.get("description", ""),
                }
            )
    return books
