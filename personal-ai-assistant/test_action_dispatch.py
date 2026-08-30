from integrations.actions import execute_action

print("=" * 60)
print("🤖 AI → ACTION DISPATCHER TEST")
print("=" * 60)

proposed_action = {
    "action_type": "create_task",
    "parameters": {
        "title": "Follow up with Dusan",
        "notes": "Follow up regarding CSP documentation."
    }
}

print()
print("AI proposed:")
print(proposed_action)

print()
print("Executing approved action...")

result = execute_action(
    action_type=proposed_action["action_type"],
    parameters=proposed_action["parameters"]
)

print()
print("Result:")
print(result)

print()
print("=" * 60)
