from integrations.calendar import (
    get_calendar_events,
    format_calendar_for_ai
)


events = get_calendar_events()

print("=" * 60)
print("📅 CALENDAR INTEGRATION TEST")
print("=" * 60)

print(f"Total events: {len(events)}")

print("\nFormatted calendar:")
print(format_calendar_for_ai(events))