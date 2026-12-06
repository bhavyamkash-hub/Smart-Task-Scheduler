class MinHeap:
    def __init__(self):
        self.heap = []
        self.pos = {}

    def __len__(self):
        return len(self.heap)

    def is_empty(self):
        return len(self.heap) == 0

    def _swap(self, i, j):
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
        self.pos[self.heap[i].id] = i
        self.pos[self.heap[j].id] = j

    def _sift_up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self.heap[i] < self.heap[parent]:
                self._swap(i, parent)
                i = parent
            else:
                break

    def _sift_down(self, i):
        n = len(self.heap)
        while True:
            smallest = i
            left = 2 * i + 1
            right = 2 * i + 2

            if left < n and self.heap[left] < self.heap[smallest]:
                smallest = left
            if right < n and self.heap[right] < self.heap[smallest]:
                smallest = right

            if smallest != i:
                self._swap(i, smallest)
                i = smallest
            else:
                break

    def push(self, task):
        if task.id in self.pos:
            return False
        self.heap.append(task)
        idx = len(self.heap) - 1
        self.pos[task.id] = idx
        self._sift_up(idx)
        return True

    def peek(self):
        if not self.heap:
            return None
        return self.heap[0]

    def pop(self):
        if not self.heap:
            return None
        if len(self.heap) == 1:
            task = self.heap.pop()
            del self.pos[task.id]
            return task
        last_idx = len(self.heap) - 1
        self._swap(0, last_idx)
        task = self.heap.pop()
        del self.pos[task.id]
        self._sift_down(0)
        return task

    def update_priority(self, task_id, new_priority):
        if task_id not in self.pos:
            return None
        idx = self.pos[task_id]
        task = self.heap[idx]
        old_priority = task.priority
        task.priority = new_priority
        if new_priority < old_priority:
            self._sift_up(idx)
        elif new_priority > old_priority:
            self._sift_down(idx)
        return task

    def delete(self, task_id):
        if task_id not in self.pos:
            return None
        idx = self.pos[task_id]
        last_idx = len(self.heap) - 1
        if idx != last_idx:
            self._swap(idx, last_idx)
        task = self.heap.pop()
        del self.pos[task_id]
        if idx < len(self.heap):
            self._sift_up(idx)
            self._sift_down(idx)
        return task

    def get_all_sorted(self):
        copy_heap = MinHeap()
        copy_heap.heap = self.heap[:]
        copy_heap.pos = self.pos.copy()
        result = []
        while not copy_heap.is_empty():
            result.append(copy_heap.pop())
        return result
