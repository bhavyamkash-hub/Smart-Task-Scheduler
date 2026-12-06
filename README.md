# Smart Task Scheduler

A Python task scheduler built around a custom Min-Heap priority queue and an index-tracking hash map, with both a command-line interface and a local web UI backed by JSON storage.

## How it works

Tasks are ordered by priority (`P1` = Critical down to `P4` = Low), with earlier deadlines (`MM-DD` or `YYYY-MM-DD`) breaking ties.

Instead of Python's `heapq` alone, `MinHeap` keeps a `pos` dictionary (`task.id -> heap index`) updated on every swap, push, and pop. That makes arbitrary priority updates and deletions `O(log n)` without scanning the heap.

### Complexity Comparison

| Operation | Unsorted List | Sorted List | Min-Heap + Hash Map |
| :--- | :--- | :--- | :--- |
| Add | `O(1)` | `O(n)` | `O(log n)` |
| View most urgent | `O(n)` | `O(1)` | `O(1)` |
| Complete | `O(n)` | `O(1)` / `O(n)` | `O(log n)` |
| Change priority | `O(n)` | `O(n)` | `O(log n)` |
| Delete | `O(n)` | `O(n)` | `O(log n)` |
| Show all in order | `O(n log n)` | `O(n)` | `O(n log n)` |

An unsorted list gives fast inserts but forces an `O(n)` scan to find or complete the top task. A sorted list gives `O(1)` peeks, but inserting, deleting, or changing priorities requires shifting elements (`O(n)`). Keeping a Min-Heap paired with `pos` handles all of them in `O(log n)` while keeping `peek()` at `O(1)`.

## Project Structure

- `task.py`: `Task` class, comparison logic (`__lt__`), and dict serialization.
- `heap.py`: 0-indexed `MinHeap` with `pos` map (`push`, `peek`, `pop`, `update_priority`, `delete`, `get_all_sorted`).
- `storage.py`: `load_tasks` and `save_tasks` for `tasks.json` (handles missing or malformed files safely).
- `manager.py`: `TaskManager` for input validation, heap operations, and persistence.
- `main.py`: Interactive CLI loop.
- `web.py` + `static/`: Standard-library HTTP server and frontend (`index.html`, `styles.css`, `app.js`) sharing the same `TaskManager` and `tasks.json`.

## Running the Project

Requires Python 3.10+ (no external packages needed).

### CLI

```bash
python main.py
```

Available commands:

- `add <title> P<1-4> <deadline>` — add a task (e.g. `add Submit DSA report P1 10-25`)
- `next` — show the most urgent task
- `complete` — complete and remove the most urgent task
- `priority <task_id> P<1-4>` — update a task's priority
- `delete <task_id>` — delete a task by ID
- `list` — list all pending tasks in urgency order
- `help` — show command list
- `exit` — save and quit

### Web Interface

```bash
python web.py
```

Then open `http://127.0.0.1:8000` in your browser. The web UI lets you add tasks, complete the top task, change priorities, delete tasks, and inspect the live `self.heap` array and `self.pos` map.

## Future Scope

- Deadline reminders and overdue alerts
- Automatic priority escalation as deadlines get closer
- Recurring tasks and categories/tags
