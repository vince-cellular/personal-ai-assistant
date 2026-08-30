from integrations.email import get_emails

print("=" * 60)
print("📧 GMAIL INTEGRATION TEST")
print("=" * 60)

emails = get_emails()

print(f"Total emails retrieved: {len(emails)}")
print()

for email in emails:
    print("-" * 60)
    print(f"Sender: {email['sender']}")
    print(f"Subject: {email['subject']}")
    print(f"Received: {email['received']}")
    print(f"Status: {email['status']}")
