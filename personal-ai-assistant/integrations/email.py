"""
Gmail integration for Personal AI Chief of Staff.

Supports:
- Reading inbox emails
- Formatting emails for AI
- Sending new emails
- Replying to existing emails
"""

import os
import base64
from email.mime.text import MIMEText

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# =========================================================
# GMAIL PERMISSIONS
# =========================================================

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send"
]


# =========================================================
# PROJECT PATHS
# =========================================================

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
    "gmail_token.json"
)


# =========================================================
# GMAIL SERVICE
# =========================================================

def get_gmail_service():

    credentials = None

    # -----------------------------------------------------
    # Load existing token
    # -----------------------------------------------------

    if os.path.exists(TOKEN_FILE):

        credentials = Credentials.from_authorized_user_file(
            TOKEN_FILE,
            SCOPES
        )

    # -----------------------------------------------------
    # Refresh or create credentials
    # -----------------------------------------------------

    if not credentials or not credentials.valid:

        if (
            credentials
            and credentials.expired
            and credentials.refresh_token
        ):

            credentials.refresh(
                Request()
            )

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

        # Save token

        with open(
            TOKEN_FILE,
            "w"
        ) as token:

            token.write(
                credentials.to_json()
            )

    # -----------------------------------------------------
    # Build Gmail API service
    # -----------------------------------------------------

    return build(
        "gmail",
        "v1",
        credentials=credentials
    )


# =========================================================
# GET EMAILS
# =========================================================

def get_emails(max_results=20):

    service = get_gmail_service()

    response = service.users().messages().list(
        userId="me",
        maxResults=max_results,
        q="in:inbox"
    ).execute()

    messages = response.get(
        "messages",
        []
    )

    emails = []

    for message in messages:

        message_data = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        payload = message_data.get(
            "payload",
            {}
        )

        headers = payload.get(
            "headers",
            []
        )

        header_dict = {
            header["name"]: header["value"]
            for header in headers
        }

        labels = message_data.get(
            "labelIds",
            []
        )

        status = (
            "unread"
            if "UNREAD" in labels
            else "read"
        )

        body = extract_email_body(
            payload
        )

        emails.append(
            {
                "id": message["id"],
                "thread_id": message_data.get(
                    "threadId",
                    ""
                ),
                "sender": header_dict.get(
                    "From",
                    "Unknown"
                ),
                "subject": header_dict.get(
                    "Subject",
                    "(No subject)"
                ),
                "received": header_dict.get(
                    "Date",
                    ""
                ),
                "body": body,
                "status": status
            }
        )

    return emails


# =========================================================
# EXTRACT EMAIL BODY
# =========================================================

def extract_email_body(payload):

    if "body" in payload:

        data = payload["body"].get(
            "data"
        )

        if data:

            return base64.urlsafe_b64decode(
                data
            ).decode(
                "utf-8",
                errors="ignore"
            )

    parts = payload.get(
        "parts",
        []
    )

    for part in parts:

        if part.get("mimeType") == "text/plain":

            data = part.get(
                "body",
                {}
            ).get(
                "data"
            )

            if data:

                return base64.urlsafe_b64decode(
                    data
                ).decode(
                    "utf-8",
                    errors="ignore"
                )

        if part.get("parts"):

            nested_body = extract_email_body(
                part
            )

            if nested_body:

                return nested_body

    return ""


# =========================================================
# FORMAT EMAILS FOR AI
# =========================================================

def format_emails_for_ai(emails):

    if not emails:

        return "No emails found."

    formatted = []

    for email in emails:

        formatted.append(
            f"""
Sender: {email.get('sender', 'Unknown')}
Subject: {email.get('subject', '(No subject)')}
Received: {email.get('received', '')}
Status: {email.get('status', '')}
Body: {email.get('body', '')}
"""
        )

    return "\n".join(
        formatted
    )


# =========================================================
# SEND NEW EMAIL
# =========================================================

def send_email(
    to,
    subject,
    body
):

    service = get_gmail_service()

    message = MIMEText(
        body
    )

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

    return result


# =========================================================
# REPLY TO EMAIL
# =========================================================

def reply_to_email(
    message_id,
    body
):

    service = get_gmail_service()

    # -----------------------------------------------------
    # Get original email
    # -----------------------------------------------------

    original = service.users().messages().get(
        userId="me",
        id=message_id,
        format="metadata",
        metadataHeaders=[
            "From",
            "To",
            "Subject",
            "Message-ID",
            "References"
        ]
    ).execute()

    headers = original.get(
        "payload",
        {}
    ).get(
        "headers",
        []
    )

    header_dict = {
        header["name"]: header["value"]
        for header in headers
    }

    sender = header_dict.get(
        "From",
        ""
    )

    subject = header_dict.get(
        "Subject",
        ""
    )

    message_id_header = header_dict.get(
        "Message-ID",
        ""
    )

    references = header_dict.get(
        "References",
        ""
    )

    # -----------------------------------------------------
    # Make sure subject starts with Re:
    # -----------------------------------------------------

    if not subject.lower().startswith(
        "re:"
    ):

        subject = "Re: " + subject

    # -----------------------------------------------------
    # Create reply
    # -----------------------------------------------------

    message = MIMEText(
        body
    )

    message["To"] = sender
    message["Subject"] = subject

    if message_id_header:

        message["In-Reply-To"] = (
            message_id_header
        )

        if references:

            message["References"] = (
                references
                + " "
                + message_id_header
            )

        else:

            message["References"] = (
                message_id_header
            )

    # -----------------------------------------------------
    # Encode
    # -----------------------------------------------------

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    # -----------------------------------------------------
    # Send reply in same thread
    # -----------------------------------------------------

    result = service.users().messages().send(
        userId="me",
        body={
            "raw": encoded_message,
            "threadId": original.get(
                "threadId"
            )
        }
    ).execute()

    return result