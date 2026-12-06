# Smart Task Scheduler

A clean, interactive Python command-line interface (CLI) for managing tasks by urgency using a custom **Priority Queue (Min-Heap)** backed by an **index-tracking hash map** and **JSON persistence**.

## Project Structure

- `task.py` — `Task` model with priority/deadline comparison (`__lt__`) and JSON serialization (`to_dict`, `from_dict`).
- `heap.py` — 0-indexed `MinHeap` with an integrated `pos` hash map (`task.id -> heap index`) for `O(1)` lookup and `O(log n)` priority updates and deletions.
- `storage.py` — Graceful JSON persistence (`load_tasks`, `save_tasks`) to `tasks.json`.
- `manager.py` — `TaskManager` coordinating input validation, heap operations, and storage.
- `main.py` — Interactive CLI loop with `> ` prompt.

## Why a Min-Heap?

| Operation | Unsorted List | Sorted List | Min-Heap + Hash Map |
| :--- | :--- | :--- | :--- |
| Add | `O(1)` | `O(n)` | **`O(log n)`** |
| View most urgent | `O(n)` | `O(1)` | **`O(1)`** |
| Complete | `O(n)` | `O(1)` / `O(n)` | **`O(log n)`** |
| Change priority | `O(n)` | `O(n)` | **`O(log n)`** |
| Delete | `O(n)` | `O(n)` | **`O(log n)`** |
| Show all in order | `O(n log n)` | `O(n)` | **`O(n log n)`** |

- **Unsorted List**: Fast insertion (`O(1)`), but finding or completing the most urgent task requires scanning all `n` tasks (`O(n)`).
- **Sorted List**: Fast `O(1)` peek, but inserting, updating priority, or deleting requires shifting elements (`O(n)`).
- **Min-Heap + Hash Map**: Balances every core operation—`O(1)` peek at the root, `O(log n)` insertion, completion, priority updates, and arbitrary deletions via `pos` index tracking, plus `O(n log n)` non-destructive sorted listing.

## Usage

Run the scheduler from the project directory:

```bash
python main.py
```

### Commands

| Command | Description |
| :--- | :--- |
| `add <title> P<1-4> <deadline>` | Add a task with priority `P1` (Critical) to `P4` (Low) and deadline (`MM-DD` or `YYYY-MM-DD`). |
| `next` | Display the most urgent task in `O(1)`. |
| `complete` | Mark and remove the most urgent task in `O(log n)`. |
| `priority <task_id> P<1-4>` | Update a task's priority by ID in `O(log n)`. |
| `delete <task_id>` | Delete a task by ID in `O(log n)`. |
| `list` | Display all pending tasks in urgency order in `O(n log n)`. |
| `help` | Print available commands. |
| `exit` | Save tasks to `tasks.json` and exit cleanly. |

### Example Session

```text
Smart Task Scheduler (type 'help' for commands)
> add Submit DSA report P1 10-25
Added: [#1] [P1] Submit DSA report (due 10-25)
> add Watch F1 qualifying P3 10-24
Added: [#2] [P3] Watch F1 qualifying (due 10-24)
> add Fix lab bug P1 10-23
Added: [#3] [P1] Fix lab bug (due 10-23)
> next
Next: [P1] Fix lab bug (due 10-23)
> complete
Done: Fix lab bug
> list
[#1] [P1] Submit DSA report (due 10-25)
[#2] [P3] Watch F1 qualifying (due 10-24)
> exit
Tasks saved. Goodbye.
```

## Future Scope

- GUI / web front end for visual task boards
- Deadline reminders and overdue notifications
- Auto-priority escalation based on deadline closeness
- Recurring tasks and task categories/tags
