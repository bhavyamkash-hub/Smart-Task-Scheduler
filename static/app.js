const toastEl = document.getElementById("toast");
const nextBodyEl = document.getElementById("next-task-body");
const taskCountEl = document.getElementById("task-count");
const taskListEl = document.getElementById("task-list");
const heapArrayEl = document.getElementById("heap-array");
const posMapEl = document.getElementById("pos-map");
const addFormEl = document.getElementById("add-form");
const titleInputEl = document.getElementById("title-input");
const priorityInputEl = document.getElementById("priority-input");
const deadlineInputEl = document.getElementById("deadline-input");

let toastTimer = null;

function showToast(message, isError = false) {
  toastEl.textContent = message;
  toastEl.className = `toast ${isError ? "error" : "info"}`;
  if (toastTimer) {
    clearTimeout(toastTimer);
  }
  toastTimer = setTimeout(() => {
    toastEl.className = "toast hidden";
  }, 3500);
}

function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = String(value);
  return div.innerHTML;
}

function renderState(state) {
  const tasks = state.tasks || [];
  const next = state.next;
  const heap = state.heap || [];
  const pos = state.pos || {};

  taskCountEl.textContent = `${tasks.length} pending`;

  if (!next) {
    nextBodyEl.innerHTML = '<p class="empty-state">No pending tasks. Add a task below to get started.</p>';
  } else {
    nextBodyEl.innerHTML = `
      <div class="next-info">
        <span class="badge badge-p${next.priority}">P${next.priority}</span>
        <span class="next-title">${escapeHtml(next.title)}</span>
        <span class="next-meta">due ${escapeHtml(next.deadline)}</span>
      </div>
      <button type="button" class="btn btn-success" id="complete-next-btn">Complete Next</button>
    `;
    document.getElementById("complete-next-btn").addEventListener("click", handleCompleteNext);
  }

  if (tasks.length === 0) {
    taskListEl.innerHTML = '<li class="empty-state">Queue is empty.</li>';
  } else {
    taskListEl.innerHTML = tasks
      .map(
        (task, index) => `
        <li class="task-item">
          <div class="task-main">
            <span class="task-id">${index + 1}.</span>
            <span class="badge badge-p${task.priority}">P${task.priority}</span>
            <span class="task-title">${escapeHtml(task.title)}</span>
            <span class="task-due">due ${escapeHtml(task.deadline)}</span>
          </div>
          <div class="task-actions">
            <select aria-label="Priority for task ${task.id}" data-id="${task.id}" class="priority-select">
              <option value="P1" ${task.priority === 1 ? "selected" : ""}>P1</option>
              <option value="P2" ${task.priority === 2 ? "selected" : ""}>P2</option>
              <option value="P3" ${task.priority === 3 ? "selected" : ""}>P3</option>
              <option value="P4" ${task.priority === 4 ? "selected" : ""}>P4</option>
            </select>
            <button type="button" class="btn btn-danger delete-btn" data-id="${task.id}">Delete</button>
          </div>
        </li>
      `
      )
      .join("");

    taskListEl.querySelectorAll(".priority-select").forEach((sel) => {
      sel.addEventListener("change", (e) => handleUpdatePriority(e.target.dataset.id, e.target.value));
    });
    taskListEl.querySelectorAll(".delete-btn").forEach((btn) => {
      btn.addEventListener("click", (e) => handleDeleteTask(e.target.dataset.id));
    });
  }

  if (heap.length === 0) {
    heapArrayEl.innerHTML = '<span class="empty-state">Heap is empty.</span>';
  } else {
    heapArrayEl.innerHTML = heap
      .map(
        (node) => `
        <div class="heap-node">
          <span class="idx">[${node.index}]</span>
          #${node.id} · P${node.priority} · ${escapeHtml(node.title)} (${escapeHtml(node.deadline)})
        </div>
      `
      )
      .join("");
  }

  const posEntries = Object.entries(pos);
  if (posEntries.length === 0) {
    posMapEl.innerHTML = '<span class="empty-state">Map is empty.</span>';
  } else {
    posMapEl.innerHTML = posEntries
      .map(([id, idx]) => `<span class="pos-chip"><strong>#${escapeHtml(id)}</strong> → idx ${idx}</span>`)
      .join("");
  }
}

async function fetchState() {
  const res = await fetch("/api/tasks");
  const data = await res.json();
  renderState(data);
}

async function handleAddTask(e) {
  e.preventDefault();
  const res = await fetch("/api/tasks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title: titleInputEl.value,
      priority: priorityInputEl.value,
      deadline: deadlineInputEl.value,
    }),
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || "Failed to add task.", true);
    return;
  }
  titleInputEl.value = "";
  deadlineInputEl.value = "";
  renderState(data.state);
  showToast(`Added: ${data.task.title}`);
}

async function handleCompleteNext() {
  const res = await fetch("/api/tasks/complete", { method: "POST" });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || "Failed to complete task.", true);
    return;
  }
  renderState(data.state);
  showToast(`Completed: ${data.completed.title}`);
}

async function handleUpdatePriority(id, priority) {
  const res = await fetch(`/api/tasks/${id}/priority`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ priority }),
  });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || "Failed to update priority.", true);
    await fetchState();
    return;
  }
  renderState(data.state);
  showToast(`Updated "${data.task.title}" to ${priority}`);
}

async function handleDeleteTask(id) {
  const res = await fetch(`/api/tasks/${id}`, { method: "DELETE" });
  const data = await res.json();
  if (!res.ok) {
    showToast(data.error || "Failed to delete task.", true);
    return;
  }
  renderState(data.state);
  showToast(`Deleted: ${data.deleted.title}`);
}

addFormEl.addEventListener("submit", handleAddTask);
fetchState();
