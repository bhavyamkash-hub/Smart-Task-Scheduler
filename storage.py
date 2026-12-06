import json
import os
from task import Task

DEFAULT_FILE = "tasks.json"


def load_tasks(filepath=DEFAULT_FILE):
    if not os.path.exists(filepath):
        return []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return []
            data = json.loads(content)
            if not isinstance(data, list):
                return []
            tasks = []
            for item in data:
                if isinstance(item, dict):
                    try:
                        tasks.append(Task.from_dict(item))
                    except (KeyError, TypeError, ValueError):
                        continue
            return tasks
    except (json.JSONDecodeError, OSError):
        return []


def save_tasks(tasks, filepath=DEFAULT_FILE):
    data = [task.to_dict() for task in tasks]
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
