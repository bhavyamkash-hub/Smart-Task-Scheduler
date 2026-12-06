from manager import TaskManager

HELP_TEXT = """Available commands:
  add <title> P<1-4> <deadline>   Add a task (e.g., add Submit DSA report P1 10-25)
  next                            Display the most urgent task
  complete                        Mark and remove the most urgent task
  priority <task_id> P<1-4>       Update priority of a task by ID
  delete <task_id>                Delete a task by ID
  list                            Display all pending tasks in urgency order
  help                            Show this help message
  exit                            Save tasks and exit"""


def handle_command(manager, raw_line):
    line = raw_line.strip()
    if not line:
        return True

    parts = line.split(maxsplit=1)
    cmd = parts[0].lower()
    args = parts[1].strip() if len(parts) > 1 else ""

    if cmd == "add":
        if not args:
            print("Usage: add <title> P<1-4> <deadline>")
            return True
        tokens = args.rsplit(maxsplit=2)
        if len(tokens) < 3:
            print("Usage: add <title> P<1-4> <deadline>")
            return True
        title, priority_str, deadline = tokens[0], tokens[1], tokens[2]
        try:
            task = manager.add_task(title, priority_str, deadline)
            print(f"Added: [#{task.id}] [P{task.priority}] {task.title} (due {task.deadline})")
        except ValueError as e:
            print(f"Error: {e}")

    elif cmd == "next":
        if args:
            print("Usage: next")
            return True
        task = manager.get_next_task()
        if task is None:
            print("No pending tasks.")
        else:
            print(f"Next: [P{task.priority}] {task.title} (due {task.deadline})")

    elif cmd == "complete":
        if args:
            print("Usage: complete")
            return True
        task = manager.complete_next_task()
        if task is None:
            print("No pending tasks to complete.")
        else:
            print(f"Done: {task.title}")

    elif cmd == "priority":
        tokens = args.split()
        if len(tokens) != 2:
            print("Usage: priority <task_id> P<1-4>")
            return True
        try:
            task = manager.update_priority(tokens[0], tokens[1])
            print(f"Updated: [#{task.id}] [P{task.priority}] {task.title} (due {task.deadline})")
        except KeyError as e:
            print(f"Error: {e.args[0]}")
        except ValueError as e:
            print(f"Error: {e}")

    elif cmd == "delete":
        tokens = args.split()
        if len(tokens) != 1:
            print("Usage: delete <task_id>")
            return True
        try:
            task = manager.delete_task(tokens[0])
            print(f"Deleted: [#{task.id}] {task.title}")
        except KeyError as e:
            print(f"Error: {e.args[0]}")
        except ValueError as e:
            print(f"Error: {e}")

    elif cmd == "list":
        if args:
            print("Usage: list")
            return True
        tasks = manager.list_tasks()
        if not tasks:
            print("No pending tasks.")
        else:
            for task in tasks:
                print(f"[#{task.id}] [P{task.priority}] {task.title} (due {task.deadline})")

    elif cmd == "help":
        print(HELP_TEXT)

    elif cmd == "exit":
        manager.save()
        print("Tasks saved. Goodbye.")
        return False

    else:
        print(f"Unknown command: '{cmd}'. Type 'help' for available commands.")

    return True


def main():
    manager = TaskManager()
    print("Smart Task Scheduler (type 'help' for commands)")
    while True:
        try:
            raw_line = input("> ")
        except (EOFError, KeyboardInterrupt):
            manager.save()
            print("\nTasks saved. Goodbye.")
            break
        if not handle_command(manager, raw_line):
            break


if __name__ == "__main__":
    main()
