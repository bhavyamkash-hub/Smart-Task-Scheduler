class Task:
    def __init__(self, task_id, title, priority, deadline, done=False):
        self.id = int(task_id)
        self.title = str(title)
        self.priority = int(priority)
        self.deadline = str(deadline)
        self.done = bool(done)

    def __lt__(self, other):
        if self.priority != other.priority:
            return self.priority < other.priority
        if self.deadline != other.deadline:
            return self.deadline < other.deadline
        return self.id < other.id

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "priority": self.priority,
            "deadline": self.deadline,
            "done": self.done,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            task_id=data["id"],
            title=data["title"],
            priority=data["priority"],
            deadline=data["deadline"],
            done=data.get("done", False),
        )
