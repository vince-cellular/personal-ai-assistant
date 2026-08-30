"""
Google Tasks integration for Personal AI Chief of Staff.
"""

import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


SCOPES = [
    "https://www.googleapis.com/auth/tasks"
]


PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


CREDENTIALS_FILE = os.path.join(
    PROJECT_ROOT,
    "credentials.json"
)


TOKEN_FILE = os.path.join(
    PROJECT_ROOT,
    "tasks_token.json"
)


def get_tasks_service():
    """
    Create and return an authenticated Google Tasks service.
    """

    credentials = None

    if os.path.exists(TOKEN_FILE):

        credentials = Credentials.from_authorized_user_file(
            TOKEN_FILE,
            SCOPES
        )

    if not credentials or not credentials.valid:

        if (
            credentials
            and credentials.expired
            and credentials.refresh_token
        ):

            credentials.refresh(Request())

        else:

            if not os.path.exists(CREDENTIALS_FILE):

                raise FileNotFoundError(
                    "credentials.json was not found in the project root."
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE,
                SCOPES
            )

            credentials = flow.run_local_server(
                port=0
            )

        with open(TOKEN_FILE, "w") as token:

            token.write(
                credentials.to_json()
            )

    return build(
        "tasks",
        "v1",
        credentials=credentials
    )


def get_tasks():

    service = get_tasks_service()

    task_lists_response = (
        service.tasklists()
        .list()
        .execute()
    )

    task_lists = task_lists_response.get(
        "items",
        []
    )

    if not task_lists:
        return []

    task_list_id = task_lists[0]["id"]

    response = (
        service.tasks()
        .list(
            tasklist=task_list_id,
            showCompleted=True,
            showHidden=False
        )
        .execute()
    )

    google_tasks = response.get(
        "items",
        []
    )

    tasks = []

    for task in google_tasks:

        if task.get("deleted"):
            continue

        status = task.get(
            "status",
            "needsAction"
        )

        if status == "completed":
            task_status = "completed"
        else:
            task_status = "open"

        title = task.get(
            "title",
            ""
        ).strip()

        if not title:
            continue

        deadline = task.get(
            "due",
            ""
        )

        if deadline:
            deadline = deadline[:10]
        else:
            deadline = "No deadline"

        tasks.append(
            {
                "id": task["id"],
                "title": title,
                "priority": "MEDIUM",
                "deadline": deadline,
                "status": task_status,
                "tasklist_id": task_list_id
            }
        )

    return tasks


def complete_task(
    task_id,
    tasklist_id
):
    """
    Mark a Google Task as completed.
    """

    service = get_tasks_service()

    updated_task = (
        service.tasks()
        .patch(
            tasklist=tasklist_id,
            task=task_id,
            body={
                "status": "completed"
            }
        )
        .execute()
    )

    return updated_task


def format_tasks_for_ai(tasks):

    if not tasks:
        return "No tasks found."

    formatted = []

    for task in tasks:

        formatted.append(
            f"""
Task: {task['title']}
Priority: {task['priority']}
Deadline: {task['deadline']}
Status: {task['status']}
"""
        )

    return "\n".join(formatted)