from app.ai_brain import analyze_day


emails = """
1. From: Jean Dupont
Subject: Urgent - Proposal validation
Jean needs the revised proposal before 11:00 today.
The client is waiting for confirmation.

2. From: Sarah Martin
Subject: Meeting next week
Sarah would like to discuss the new project sometime next week.
No urgent action required.

3. From: LinkedIn
Subject: Weekly newsletter
Weekly industry news and updates.
"""


calendar = """
1. 10:00 - 10:30
Team meeting

2. 14:00 - 15:00
Client meeting about the proposal

3. 16:30 - 18:00
Deep work
"""


tasks = """
1. Finish client proposal - HIGH PRIORITY - deadline today at 11:00

2. Prepare presentation for next week's meeting - MEDIUM PRIORITY

3. Review LinkedIn newsletter - LOW PRIORITY
"""


result = analyze_day(
    emails=emails,
    calendar=calendar,
    tasks=tasks
)


print("\n")
print("=" * 60)
print("🤖 PERSONAL AI CHIEF OF STAFF")
print("=" * 60)
print(result)
print("=" * 60)