
import sys
from tasks.task_manager import add_task, list_tasks, complete_task, delete_task

def print_usage():
	print("""
Usage:
  python main.py add "task description"   # Add a new task
  python main.py list                     # List all tasks
  python main.py complete <task_id>       # Mark a task as complete
  python main.py delete <task_id>         # Delete a task
	""")

def main():
	if len(sys.argv) < 2:
		print_usage()
		return
	cmd = sys.argv[1]
	if cmd == "add" and len(sys.argv) >= 3:
		desc = " ".join(sys.argv[2:])
		task_id = add_task(desc)
		print(f"Added task {task_id}: {desc}")
	elif cmd == "list":
		tasks = list_tasks()
		if not tasks:
			print("No tasks found.")
		for t in tasks:
			status = "✔" if t["completed"] else "✗"
			print(f"[{status}] {t['id']}: {t['description']}")
	elif cmd == "complete" and len(sys.argv) == 3:
		if complete_task(sys.argv[2]):
			print(f"Task {sys.argv[2]} marked as complete.")
		else:
			print("Task not found.")
	elif cmd == "delete" and len(sys.argv) == 3:
		delete_task(sys.argv[2])
		print(f"Task {sys.argv[2]} deleted.")
	else:
		print_usage()

if __name__ == "__main__":
	main()
