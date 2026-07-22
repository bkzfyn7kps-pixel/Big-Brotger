"""Formats the gathered data into the "Olivia's Nightcap" digest."""
import datetime


def format_digest(
    tomorrow_date: datetime.date,
    events: list[dict],
    venue_buzz: dict,
    shows: list[dict],
    books: list[dict],
) -> str:
    lines = [f"🌙 Olivia's Nightcap — {tomorrow_date.strftime('%A, %B %-d')}", ""]

    lines.append("**Tomorrow's Schedule**")
    if events:
        for e in events:
            location = f" ({e['location']})" if e.get("location") else ""
            lines.append(f"- {e['start']} — {e['summary']}{location}")
    else:
        lines.append("- Nothing on the calendar. A free day!")
    lines.append("")

    lines.append("**Michigan Wedding Venue Buzz**")
    reddit_posts = venue_buzz.get("reddit", [])[:5]
    web_posts = venue_buzz.get("web", [])[:5]
    if reddit_posts or web_posts:
        for p in reddit_posts:
            lines.append(f"- (r/{p['subreddit']}) {p['title']} — {p['url']}")
        for p in web_posts:
            lines.append(f"- {p.get('title')} — {p.get('url')}")
    else:
        lines.append("- Nothing notable turned up today.")
    lines.append("")

    lines.append("**New for You This Week**")
    if shows:
        for s in shows:
            lines.append(f"- [{s['kind'].title()}] {s['name']} ({s['first_air_date']})")
    if books:
        for b in books:
            authors = ", ".join(b.get("authors", [])) or "Unknown author"
            lines.append(f"- [Book] {b['title']} by {authors} ({b['publishedDate']})")
    if not shows and not books:
        lines.append("- Nothing new hitting in the next 7 days.")

    return "\n".join(lines)
