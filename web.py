import json
import mimetypes
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from manager import TaskManager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

manager_lock = threading.Lock()
manager = TaskManager(os.path.join(BASE_DIR, "tasks.json"))


def build_state():
    with manager_lock:
        next_task = manager.get_next_task()
        sorted_tasks = manager.list_tasks()
        heap_snapshot = [
            {
                "index": idx,
                "id": task.id,
                "title": task.title,
                "priority": task.priority,
                "deadline": task.deadline,
            }
            for idx, task in enumerate(manager.heap.heap)
        ]
        pos_snapshot = {str(k): v for k, v in manager.heap.pos.items()}
        return {
            "next": next_task.to_dict() if next_task else None,
            "tasks": [t.to_dict() for t in sorted_tasks],
            "heap": heap_snapshot,
            "pos": pos_snapshot,
        }


class SchedulerHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, filepath):
        if not os.path.isfile(filepath):
            self.send_error(404, "Not Found")
            return
        mime_type, _ = mimetypes.guess_type(filepath)
        if not mime_type:
            mime_type = "application/octet-stream"
        with open(filepath, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", f"{mime_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/":
            self._send_file(os.path.join(STATIC_DIR, "index.html"))
            return

        if path.startswith("/static/"):
            rel_path = os.path.normpath(path[len("/static/"):])
            if rel_path.startswith("..") or os.path.isabs(rel_path):
                self.send_error(403, "Forbidden")
                return
            self._send_file(os.path.join(STATIC_DIR, rel_path))
            return

        if path == "/api/tasks":
            self._send_json(200, build_state())
            return

        self.send_error(404, "Not Found")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/tasks":
            try:
                data = self._read_json_body()
                title = str(data.get("title", ""))
                priority = str(data.get("priority", ""))
                deadline = str(data.get("deadline", ""))
                with manager_lock:
                    task = manager.add_task(title, priority, deadline)
                self._send_json(201, {"task": task.to_dict(), "state": build_state()})
            except (ValueError, json.JSONDecodeError) as e:
                self._send_json(400, {"error": str(e)})
            return

        if path == "/api/tasks/complete":
            with manager_lock:
                task = manager.complete_next_task()
            if task is None:
                self._send_json(404, {"error": "No pending tasks to complete."})
                return
            self._send_json(200, {"completed": task.to_dict(), "state": build_state()})
            return

        self.send_error(404, "Not Found")

    def do_PATCH(self):
        parsed = urlparse(self.path)
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) == 4 and parts[0] == "api" and parts[1] == "tasks" and parts[3] == "priority":
            task_id = parts[2]
            try:
                data = self._read_json_body()
                priority = str(data.get("priority", ""))
                with manager_lock:
                    task = manager.update_priority(task_id, priority)
                self._send_json(200, {"task": task.to_dict(), "state": build_state()})
            except KeyError as e:
                self._send_json(404, {"error": e.args[0]})
            except (ValueError, json.JSONDecodeError) as e:
                self._send_json(400, {"error": str(e)})
            return

        self.send_error(404, "Not Found")

    def do_DELETE(self):
        parsed = urlparse(self.path)
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "tasks":
            task_id = parts[2]
            try:
                with manager_lock:
                    task = manager.delete_task(task_id)
                self._send_json(200, {"deleted": task.to_dict(), "state": build_state()})
            except KeyError as e:
                self._send_json(404, {"error": e.args[0]})
            except ValueError as e:
                self._send_json(400, {"error": str(e)})
            return

        self.send_error(404, "Not Found")


def run_server(host="127.0.0.1", port=8000):
    server = ThreadingHTTPServer((host, port), SchedulerHandler)
    print(f"Smart Task Scheduler web app running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
    finally:
        with manager_lock:
            manager.save()
        server.server_close()


if __name__ == "__main__":
    run_server()
