"""Fetches tomorrow's events from Google Calendar."""
import datetime
import os
import zoneinfo

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def _load_credentials(credentials_file: str, token_file: str) -> Credentials:
    creds = None
    if os.path.exists(token_file):
        creds = Credentials.from_authorized_user_file(token_file, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_file, "w") as f:
            f.write(creds.to_json())
    return creds


def get_tomorrows_events(
    credentials_file: str,
    token_file: str,
    timezone_name: str = "America/New_York",
    calendar_id: str = "primary",
) -> list[dict]:
    """Returns a list of {summary, start, end, location} for tomorrow's events."""
    tz = zoneinfo.ZoneInfo(timezone_name)
    now = datetime.datetime.now(tz)
    tomorrow = (now + datetime.timedelta(days=1)).date()
    start_of_day = datetime.datetime.combine(tomorrow, datetime.time.min, tz)
    end_of_day = datetime.datetime.combine(tomorrow, datetime.time.max, tz)

    creds = _load_credentials(credentials_file, token_file)
    service = build("calendar", "v3", credentials=creds)

    result = (
        service.events()
        .list(
            calendarId=calendar_id,
            timeMin=start_of_day.isoformat(),
            timeMax=end_of_day.isoformat(),
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )

    events = []
    for item in result.get("items", []):
        start = item["start"].get("dateTime", item["start"].get("date"))
        end = item["end"].get("dateTime", item["end"].get("date"))
        events.append(
            {
                "summary": item.get("summary", "(no title)"),
                "start": start,
                "end": end,
                "location": item.get("location", ""),
            }
        )
    return events
