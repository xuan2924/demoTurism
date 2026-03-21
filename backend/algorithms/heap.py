from typing import List, Tuple, Any

class MinHeap:
    """手写小顶堆实现，支持懒删除"""
    
    def __init__(self, capacity: int = None):
        self.heap: List[Tuple[float, Any]] = []
        self.capacity = capacity
        self.size = 0
    
    def push(self, item: Tuple[float, Any]) -> None:
        """向堆中添加元素"""
        if self.capacity and self.size >= self.capacity:
            if item[0] > self.peek_min():
                self.pop()
            else:
                return
        
        self.heap.append(item)
        self.size += 1
        self._sift_up(len(self.heap) - 1)
    
    def pop(self) -> Tuple[float, Any]:
        """弹出堆顶元素"""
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
        """查看堆顶元素的最小值"""
        if not self.heap:
            raise IndexError("peek from empty heap")
        return self.heap[0][0]
    
    def _sift_up(self, idx: int) -> None:
        """向上调整堆"""
        parent_idx = (idx - 1) // 2
        while idx > 0 and self.heap[idx][0] < self.heap[parent_idx][0]:
            self.heap[idx], self.heap[parent_idx] = self.heap[parent_idx], self.heap[idx]
            idx = parent_idx
            parent_idx = (idx - 1) // 2
    
    def _sift_down(self, idx: int) -> None:
        """向下调整堆"""
        left_child = 2 * idx + 1
        right_child = 2 * idx + 2
        smallest = idx
        
        if left_child < len(self.heap) and self.heap[left_child][0] < self.heap[smallest][0]:
            smallest = left_child
        
        if right_child < len(self.heap) and self.heap[right_child][0] < self.heap[smallest][0]:
            smallest = right_child
        
        if smallest != idx:
            self.heap[idx], self.heap[smallest] = self.heap[smallest], self.heap[idx]
            self._sift_down(smallest)
    
    def to_sorted_list(self, desc: bool = False) -> List[Tuple[float, Any]]:
        """转换为排序列表"""
        sorted_list = sorted(self.heap, key=lambda x: x[0], reverse=desc)
        return sorted_list
    
    def __len__(self) -> int:
        return self.size
    
    def __bool__(self) -> bool:
        return len(self.heap) > 0

def top_k_recommend(items: List[Any], k: int, score_fn) -> List[Any]:
    """Top-K推荐算法，使用容量为K的小顶堆"""
    heap = MinHeap(capacity=k)
    
    for item in items:
        score = score_fn(item)
        if heap.size < k:
            heap.push((score, item))
        elif score > heap.peek_min():
            heap.pop()
            heap.push((score, item))
    
    # 返回按分数降序排列的结果
    result = heap.to_sorted_list(desc=True)
    return [item[1] for item in result]
