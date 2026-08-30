from integrations.actions import execute_action

print("=" * 60)
print("⚡ ACTIONS LAYER TEST")
print("=" * 60)

result = execute_action(
    action_type="create_task",
    parameters={
        "title": "TEST - Personal AI Chief of Staff",
        "notes": "Created by Actions Layer test."
    }
)

print()
print("Result:")
print(result)
print()
print("=" * 60)
