from integrations.tasks import (
    get_tasks,
    format_tasks_for_ai
)


tasks = get_tasks()

print("=" * 60)
print("✅ TASKS INTEGRATION TEST")
print("=" * 60)

print(f"Total tasks: {len(tasks)}")

print("\nFormatted tasks:")
print(format_tasks_for_ai(tasks))