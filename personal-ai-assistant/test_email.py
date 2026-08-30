from integrations.email import get_emails, format_emails_for_ai


emails = get_emails()

print("=" * 60)
print("📧 EMAIL INTEGRATION TEST")
print("=" * 60)

print(f"Total emails: {len(emails)}")

print("\nFormatted emails:")
print(format_emails_for_ai(emails))