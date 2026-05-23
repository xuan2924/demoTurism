from typing import Any, List, Tuple


class MinHeap:
    """手写小顶堆实现，支持可选容量限制。"""

    def __init__(self, capacity: int | None = None):
        self.heap: List[Tuple[float, Any]] = []
        self.capacity = capacity
        self.size = 0

    def push(self, item: Tuple[float, Any]) -> None:
        if self.capacity and self.size >= self.capacity:
            if item[0] > self.peek_min():
                self.pop()
            else:
                return

        self.heap.append(item)
        self.size += 1
        self._sift_up(len(self.heap) - 1)

    def pop(self) -> Tuple[float, Any]:
        if not self.heap:
            raise IndexError("pop from empty heap")

        min_item = self.heap[0]
        last_item = self.heap.pop()
        self.size -= 1

        if self.heap:
            self.heap[0] = last_item
            self._sift_down(0)

        return min_item

    def peek_min(self) -> float:
        if not self.heap:
            raise IndexError("peek from empty heap")
        return self.heap[0][0]

    def is_empty(self) -> bool:
        return len(self.heap) == 0

    def __len__(self) -> int:
        return len(self.heap)

    def __bool__(self) -> bool:
        return len(self.heap) > 0

    def to_sorted_list(self, desc: bool = False) -> List[Tuple[float, Any]]:
        return sorted(self.heap, key=lambda item: item[0], reverse=desc)

    def _sift_up(self, idx: int) -> None:
        parent_idx = (idx - 1) // 2
        while idx > 0 and self.heap[idx][0] < self.heap[parent_idx][0]:
            self.heap[idx], self.heap[parent_idx] = self.heap[parent_idx], self.heap[idx]
            idx = parent_idx
            parent_idx = (idx - 1) // 2

    def _sift_down(self, idx: int) -> None:
        size = len(self.heap)
        while True:
            left = 2 * idx + 1
            right = 2 * idx + 2
            smallest = idx

            if left < size and self.heap[left][0] < self.heap[smallest][0]:
                smallest = left
            if right < size and self.heap[right][0] < self.heap[smallest][0]:
                smallest = right

            if smallest == idx:
                break

            self.heap[idx], self.heap[smallest] = self.heap[smallest], self.heap[idx]
            idx = smallest
