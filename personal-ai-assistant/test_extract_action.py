from app.ai_brain import extract_action

analysis = """
The user should follow up with Dusan regarding the CSP documentation.
Ask for an ETA and confirm whether any documents are missing.
"""

action = extract_action(analysis)

print("=" * 60)
print("🤖 EXTRACTED AI ACTION")
print("=" * 60)
print(action)
