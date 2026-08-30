"""
Calendar integration.

For now this module uses mock calendar events.
Later we can connect it to Google Calendar or Outlook.
"""


def get_calendar_events():
    """
    Return today's calendar events.
    """

    events = [
        {
            "id": "event_001",
            "title": "Team Meeting",
            "start": "10:00",
            "end": "10:30",
            "type": "meeting"
        },
        {
            "id": "event_002",
            "title": "Client Meeting",
            "start": "14:00",
            "end": "15:00",
            "type": "meeting"
        },
        {
            "id": "event_003",
            "title": "Deep Work",
            "start": "16:30",
            "end": "18:00",
            "type": "focus"
        }
    ]

    return events


def format_calendar_for_ai(events):
    """
    Convert calendar events into text for the AI brain.
    """

    formatted = []

    for event in events:

        formatted.append(
            f"""
Time: {event['start']} - {event['end']}
Title: {event['title']}
Type: {event['type']}
"""
        )

    return "\n".join(formatted)