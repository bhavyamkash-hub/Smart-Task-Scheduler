from datetime import datetime
from heap import MinHeap
from storage import DEFAULT_FILE, load_tasks, save_tasks
from task import Task


class TaskManager:
    def __init__(self, filepath=DEFAULT_FILE):
        self.filepath = filepath
        self.heap = MinHeap()
        self.next_id = 1
        self._load()

    def _load(self):
        tasks = load_tasks(self.filepath)
        max_id = 0
        for task in tasks:
            if task.id > max_id:
                max_id = task.id
            if not task.done:
                self.heap.push(task)
        self.next_id = max_id + 1

    def save(self):
        save_tasks(self.heap.heap, self.filepath)

    def _validate_priority(self, priority_str):
        cleaned = priority_str.strip().upper()
        if cleaned.startswith("P"):
            cleaned = cleaned[1:]
        if not cleaned.isdigit():
            raise ValueError("Priority must be P1, P2, P3, or P4.")
        priority = int(cleaned)
        if priority < 1 or priority > 4:
            raise ValueError("Priority must be between 1 and 4 (P1-P4).")
        return priority

    def _validate_deadline(self, deadline_str):
        cleaned = deadline_str.strip()
        for fmt in ("%m-%d", "%Y-%m-%d"):
            try:
                datetime.strptime(cleaned, fmt)
                return cleaned
            except ValueError:
                continue
        raise ValueError("Deadline must be in MM-DD or YYYY-MM-DD format.")

    def _validate_task_id(self, id_str):
        cleaned = id_str.strip()
        if not cleaned.isdigit():
            raise ValueError("Task ID must be a valid positive integer.")
        return int(cleaned)

    def add_task(self, title, priority_str, deadline_str):
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValueError("Task title cannot be empty.")
        priority = self._validate_priority(priority_str)
        deadline = self._validate_deadline(deadline_str)
        task = Task(self.next_id, cleaned_title, priority, deadline)
        self.next_id += 1
        self.heap.push(task)
        self.save()
        return task

    def get_next_task(self):
        return self.heap.peek()

    def complete_next_task(self):
        task = self.heap.pop()
        if task is None:
            return None
        task.done = True
        self.save()
        return task

    def update_priority(self, id_str, priority_str):
        task_id = self._validate_task_id(id_str)
        priority = self._validate_priority(priority_str)
        task = self.heap.update_priority(task_id, priority)
        if task is None:
            raise KeyError(f"Task with ID {task_id} not found.")
        self.save()
        return task

    def delete_task(self, id_str):
        task_id = self._validate_task_id(id_str)
        task = self.heap.delete(task_id)
        if task is None:
            raise KeyError(f"Task with ID {task_id} not found.")
        self.save()
        return task

    def list_tasks(self):
        return self.heap.get_all_sorted()
