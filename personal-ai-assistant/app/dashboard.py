import sys
import os
from datetime import datetime

import streamlit as st

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.ai_brain import analyze_day, extract_action

from integrations.email import (
    get_emails,
    format_emails_for_ai
)

from integrations.calendar import (
    get_calendar_events,
    format_calendar_for_ai
)

from integrations.tasks import (
    get_tasks,
    format_tasks_for_ai
)

from integrations.actions import execute_action


st.set_page_config(
    page_title="Personal AI Chief of Staff",
    page_icon="🤖",
    layout="wide"
)


# =========================================================
# SESSION STATE
# =========================================================

if "ai_result" not in st.session_state:
    st.session_state.ai_result = None

if "proposed_action" not in st.session_state:
    st.session_state.proposed_action = None

if "action_result" not in st.session_state:
    st.session_state.action_result = None


# =========================================================
# HELPERS
# =========================================================

def normalize_email(email):

    if isinstance(email, dict):
        return email

    return {
        "id": "",
        "sender": str(email),
        "subject": "",
        "received": "",
        "body": str(email),
        "status": "unread"
    }


# =========================================================
# LOAD DATA
# =========================================================

try:
    raw_emails = get_emails()
except Exception as e:
    st.error(f"Unable to load Gmail: {e}")
    raw_emails = []

try:
    calendar_data = get_calendar_events()
except Exception as e:
    st.error(f"Unable to load Calendar: {e}")
    calendar_data = []

try:
    tasks_data = get_tasks()
except Exception as e:
    st.error(f"Unable to load Tasks: {e}")
    tasks_data = []


emails_data = [
    normalize_email(email)
    for email in raw_emails
]


# =========================================================
# METRICS
# =========================================================

unread_emails = [
    email for email in emails_data
    if email.get("status", "").lower() == "unread"
]

urgent_emails = [
    email for email in emails_data
    if (
        "urgent" in email.get("subject", "").lower()
        or "deadline" in email.get("body", "").lower()
    )
]

meetings = [
    event for event in calendar_data
    if isinstance(event, dict)
    and event.get("type") == "meeting"
]

follow_ups = [
    task for task in tasks_data
    if isinstance(task, dict)
    and "follow" in task.get("title", "").lower()
]

completed_tasks = [
    task for task in tasks_data
    if isinstance(task, dict)
    and task.get("status") == "completed"
]


# =========================================================
# HEADER
# =========================================================

st.title("🤖 Personal AI Chief of Staff")

st.write("Good morning 👋")

st.write(
    datetime.now().strftime("%A, %d %B %Y")
)


# =========================================================
# PRIORITIES
# =========================================================

st.header("🎯 Today's Priorities")

col1, col2, col3 = st.columns(3)

with col1:
    st.error("🔴 HIGH PRIORITY")
    st.subheader("Respond to client proposal")
    st.write("Client is waiting for your response.")

with col2:
    st.warning("🟠 MEDIUM PRIORITY")
    st.subheader("Prepare afternoon meeting")
    st.write("30 minutes preparation recommended.")

with col3:
    st.info("🟡 FOLLOW-UP")
    st.subheader("Follow up with supplier")
    st.write("No response for 3 days.")


# =========================================================
# CALENDAR
# =========================================================

st.header("📅 Today's Calendar")

if calendar_data:

    columns = st.columns(len(calendar_data))

    for column, event in zip(columns, calendar_data):

        with column:

            if isinstance(event, dict):

                st.metric(
                    event.get("start", ""),
                    event.get("title", "Event")
                )

else:

    st.info("No calendar events found.")


# =========================================================
# INBOX
# =========================================================

st.header("📧 Inbox")

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Unread", len(unread_emails))

with c2:
    st.metric("Requires Action", len(unread_emails))

with c3:
    st.metric("Urgent", len(urgent_emails))

st.write(
    f"🔴 {len(urgent_emails)} urgent emails"
)

st.write(
    f"🟠 {len(unread_emails)} emails requiring a response"
)


# =========================================================
# RECENT EMAILS
# =========================================================

with st.expander("📨 View recent Gmail emails"):

    for email in emails_data[:10]:

        st.write(
            f"**{email.get('sender', 'Unknown')}** — "
            f"{email.get('subject', 'No subject')}"
        )

        st.caption(
            f"{email.get('received', '')} · "
            f"{email.get('status', '')}"
        )

        st.divider()


# =========================================================
# AI BRAIN
# =========================================================

st.header("🧠 AI Recommendation")

if st.button(
    "🧠 Analyze My Day",
    use_container_width=True
):

    try:

        emails = format_emails_for_ai(
            emails_data
        )

        calendar = format_calendar_for_ai(
            calendar_data
        )

        tasks = format_tasks_for_ai(
            tasks_data
        )

        with st.spinner(
            "Analyzing your emails, calendar and tasks..."
        ):

            analysis = analyze_day(
                emails=emails,
                calendar=calendar,
                tasks=tasks
            )

        st.session_state.ai_result = analysis

        # =================================================
        # DYNAMIC ACTION EXTRACTION
        # =================================================

        with st.spinner(
            "Identifying the best executable action..."
        ):

            action = extract_action(
                analysis
            )

        st.session_state.proposed_action = action

        st.success(
            "Daily analysis completed."
        )

    except Exception as e:

        st.error(
            f"AI analysis failed: {e}"
        )


# =========================================================
# DISPLAY AI ANALYSIS
# =========================================================

if st.session_state.ai_result:

    st.markdown(
        st.session_state.ai_result
    )


# =========================================================
# ACTIONS
# =========================================================

st.divider()

st.header("⚡ Actions")

st.write(
    "The AI has proposed the following action. "
    "Nothing will happen until you approve it."
)


if st.session_state.proposed_action:

    action = st.session_state.proposed_action

    st.warning(
        "⚠️ Action requires your approval."
    )

    st.write(
        f"**Action:** `{action.get('action_type')}`"
    )

    st.json(
        action.get("parameters", {})
    )

    approve_col, reject_col = st.columns(2)

    with approve_col:

        if st.button(
            "✅ Approve & Execute",
            use_container_width=True
        ):

            try:

                result = execute_action(
                    action_type=action["action_type"],
                    parameters=action["parameters"]
                )

                st.session_state.action_result = result

                if result.get("success"):

                    st.session_state.proposed_action = None

                    st.success(
                        result.get(
                            "message",
                            "Action executed successfully."
                        )
                    )

                else:

                    st.error(
                        result.get(
                            "message",
                            "Action failed."
                        )
                    )

            except Exception as e:

                st.error(
                    f"Action execution failed: {e}"
                )

    with reject_col:

        if st.button(
            "❌ Reject",
            use_container_width=True
        ):

            st.session_state.proposed_action = None

            st.info(
                "Action rejected. Nothing was executed."
            )


# =========================================================
# ACTION RESULT
# =========================================================

if st.session_state.action_result:

    st.success("✅ Last action result")

    st.json(
        st.session_state.action_result
    )


# =========================================================
# WEEKLY SUMMARY
# =========================================================

st.header("📊 This Week")

w1, w2, w3, w4 = st.columns(4)

with w1:
    st.metric("Meetings", len(meetings))

with w2:
    st.metric("Emails", len(emails_data))

with w3:
    st.metric("Tasks Completed", len(completed_tasks))

with w4:
    st.metric("Follow-ups", len(follow_ups))


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("🤖 AI Chief of Staff")

st.sidebar.write(
    "Your personal productivity assistant."
)

st.sidebar.divider()

st.sidebar.subheader(
    "Connected services"
)

st.sidebar.write("📧 Gmail")
st.sidebar.write("📅 Calendar")
st.sidebar.write("✅ Google Tasks")

st.sidebar.divider()

st.sidebar.subheader(
    "Coming soon"
)

st.sidebar.write("🎙️ Meeting transcription")
st.sidebar.write("📝 Meeting reports")
st.sidebar.write("📊 Weekly review")
st.sidebar.write("📈 Monthly performance analysis")
st.sidebar.write("📅 Meeting booking")
