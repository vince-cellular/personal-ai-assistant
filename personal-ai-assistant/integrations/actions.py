"""
Actions Layer for Personal AI Chief of Staff.

Gmail and Google Tasks use real Google APIs.
Calendar remains mock until Google Calendar authentication
is implemented.
"""

import base64
from email.mime.text import MIMEText

from integrations.email import get_gmail_service
from integrations.tasks import get_tasks_service


# ============================================================
# GMAIL
# ============================================================

def send_email(to, subject, body):
    """
    Send an email using Gmail.
    """

    service = get_gmail_service()

    message = MIMEText(body)

    message["to"] = to
    message["subject"] = subject

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    result = service.users().messages().send(
        userId="me",
        body={
            "raw": encoded_message
        }
    ).execute()

    return {
        "success": True,
        "action": "send_email",
        "message_id": result.get("id"),
        "message": f"Email sent successfully to {to}"
    }


# ============================================================
# GOOGLE TASKS
# ============================================================

def create_task(
    title,
    notes="",
    due=None,
    task_list_id=None
):
    """
    Create a Google Task.
    """

    service = get_tasks_service()

    if task_list_id is None:

        response = service.tasklists().list(
            maxResults=10
        ).execute()

        task_lists = response.get(
            "items",
            []
        )

        if not task_lists:

            raise RuntimeError(
                "No Google Tasks list was found."
            )

        task_list_id = task_lists[0]["id"]

    task = {
        "title": title
    }

    if notes:
        task["notes"] = notes

    if due:
        task["due"] = due

    result = service.tasks().insert(
        tasklist=task_list_id,
        body=task
    ).execute()

    return {
        "success": True,
        "action": "create_task",
        "task_id": result.get("id"),
        "title": result.get("title"),
        "message": f"Task created: {result.get('title')}"
    }


def complete_task(
    task_id,
    task_list_id=None
):
    """
    Mark a Google Task as completed.
    """

    service = get_tasks_service()

    if task_list_id is None:

        response = service.tasklists().list(
            maxResults=10
        ).execute()

        task_lists = response.get(
            "items",
            []
        )

        if not task_lists:

            raise RuntimeError(
                "No Google Tasks list was found."
            )

        task_list_id = task_lists[0]["id"]

    result = service.tasks().patch(
        tasklist=task_list_id,
        task=task_id,
        body={
            "status": "completed"
        }
    ).execute()

    return {
        "success": True,
        "action": "complete_task",
        "task_id": result.get("id"),
        "status": result.get("status"),
        "message": "Task marked as completed."
    }


# ============================================================
# CALENDAR
# ============================================================

def create_calendar_event(
    title,
    start_datetime,
    end_datetime,
    description=""
):
    """
    Calendar action placeholder.

    Google Calendar authentication has not yet been implemented.
    """

    return {
        "success": False,
        "action": "create_calendar_event",
        "status": "not_connected",
        "message": (
            "Google Calendar actions are not connected yet."
        ),
        "requested_event": {
            "title": title,
            "start": start_datetime,
            "end": end_datetime,
            "description": description
        }
    }


# ============================================================
# ACTION DISPATCHER
# ============================================================

def execute_action(
    action_type,
    parameters
):
    """
    Central action dispatcher.

    Supported actions:

    - send_email
    - create_task
    - complete_task
    - create_calendar_event
    """

    if not isinstance(
        parameters,
        dict
    ):

        raise TypeError(
            "parameters must be a dictionary."
        )

    if action_type == "send_email":

        return send_email(
            to=parameters["to"],
            subject=parameters["subject"],
            body=parameters["body"]
        )

    if action_type == "create_task":

        return create_task(
            title=parameters["title"],
            notes=parameters.get(
                "notes",
                ""
            ),
            due=parameters.get(
                "due"
            ),
            task_list_id=parameters.get(
                "task_list_id"
            )
        )

    if action_type == "complete_task":

        return complete_task(
            task_id=parameters["task_id"],
            task_list_id=parameters.get(
                "task_list_id"
            )
        )

    if action_type == "create_calendar_event":

        return create_calendar_event(
            title=parameters["title"],
            start_datetime=parameters["start_datetime"],
            end_datetime=parameters["end_datetime"],
            description=parameters.get(
                "description",
                ""
            )
        )

    raise ValueError(
        f"Unknown action type: {action_type}"
    )
