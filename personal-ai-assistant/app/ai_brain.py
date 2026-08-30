import os

from dotenv import load_dotenv
from openai import OpenAI

from app.prompts import SYSTEM_PROMPT


load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)


def analyze_day(emails, calendar, tasks):

    user_prompt = f"""
EMAILS:
{emails}

CALENDAR:
{calendar}

TASKS:
{tasks}

Analyze the user's day.

Identify:

1. The most important priority.
2. Urgent actions.
3. Recommended order of work.
4. Important deadlines.
5. Calendar conflicts or risks.
6. Lower-priority tasks that can wait.
7. Important follow-ups.

Be practical, concise and action-oriented.

Prioritize business-critical and time-sensitive actions.

Do not invent information.
"""

    response = client.chat.completions.create(
        model="gpt-5-mini",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    )

    return response.choices[0].message.content


def classify_emails(emails):

    """
    Classify emails by urgency and required action.
    """

    if not emails:
        return []

    email_text = ""

    for email in emails:
        email_text += f"""
ID: {email.get('id', '')}
Sender: {email.get('sender', '')}
Subject: {email.get('subject', '')}
Body: {email.get('body', '')}
Status: {email.get('status', '')}

"""

    prompt = f"""
Classify the following emails.

{email_text}

For each email return:

- id
- priority: HIGH, MEDIUM, LOW
- requires_action: true or false
- reason

Return the result as a simple list.
"""

    response = client.chat.completions.create(
        model="gpt-5-mini",
        messages=[
            {
                "role": "system",
                "content": "You are an email triage assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content

def extract_action(ai_analysis):
    """
    Convert the AI's daily analysis into one executable action.

    Returns a dictionary compatible with execute_action().
    """

    prompt = f"""
You are an action extraction system.

Below is an AI-generated daily analysis:

{ai_analysis}

Identify ONE concrete action that can safely be executed
through the Personal AI Chief of Staff Actions Layer.

Supported action types:

- create_task
- complete_task
- send_email

Return ONLY valid JSON.

For create_task use:

{{
    "action_type": "create_task",
    "parameters": {{
        "title": "...",
        "notes": "..."
    }}
}}

For send_email use:

{{
    "action_type": "send_email",
    "parameters": {{
        "to": "...",
        "subject": "...",
        "body": "..."
    }}
}}

For complete_task use:

{{
    "action_type": "complete_task",
    "parameters": {{
        "task_id": "..."
    }}
}}

Important rules:

- Do not invent email addresses.
- Do not invent task IDs.
- Only create an action supported by the information provided.
- Prefer create_task when there is a clear follow-up action.
- Return ONLY JSON.
"""

    response = client.chat.completions.create(
        model="gpt-5-mini",
        messages=[
            {
                "role": "system",
                "content": "You extract safe executable actions from AI recommendations."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    import json

    content = response.choices[0].message.content.strip()

    return json.loads(content)
