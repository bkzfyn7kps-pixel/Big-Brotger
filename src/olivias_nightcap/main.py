"""CLI entrypoint: gathers everything and prints tonight's Olivia's Nightcap.

Run nightly (e.g. via cron at 9pm local time) with:
    python -m olivias_nightcap.main
"""
import datetime
import os
import zoneinfo

from dotenv import load_dotenv

from . import calendar_source, digest, entertainment, venue_trends


def main() -> None:
    load_dotenv()
    tz_name = os.environ.get("DIGEST_TIMEZONE", "America/New_York")
    tz = zoneinfo.ZoneInfo(tz_name)
    tomorrow_date = (datetime.datetime.now(tz) + datetime.timedelta(days=1)).date()

    events = calendar_source.get_tomorrows_events(
        credentials_file=os.environ["GOOGLE_CALENDAR_CREDENTIALS_FILE"],
        token_file=os.environ["GOOGLE_CALENDAR_TOKEN_FILE"],
        timezone_name=tz_name,
    )

    venue_buzz = venue_trends.gather_michigan_wedding_venue_buzz()

    tmdb_api_key = os.environ.get("TMDB_API_KEY", "")
    shows = entertainment.upcoming_reality_and_adaptation_shows(tmdb_api_key) if tmdb_api_key else []
    books = entertainment.upcoming_romance_books()

    print(digest.format_digest(tomorrow_date, events, venue_buzz, shows, books))


if __name__ == "__main__":
    main()
