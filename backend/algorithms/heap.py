from typing import List, Tuple, Any

class MinHeap:
    """手写小顶堆实现，支持懒删除和可选容量限制"""
    
    def __init__(self, capacity: int = None):
        """
        初始化最小堆
        
        Args:
            capacity: 最大容量，用于Top-K功能。如果为None，则无限制
        """
        self.heap: List[Tuple[float, Any]] = []
        self.capacity = capacity
        self.size = 0
    
    def push(self, item: Tuple[float, Any]) -> None:
        """
        向堆中添加元素
        
        对于有容量限制的堆（Top-K场景），如果堆已满且新元素大于堆顶，
        则弹出堆顶后再插入新元素。这样保证堆中总是保持K个最大的元素。
        """
        if self.capacity and self.size >= self.capacity:
            # 堆已满：只有当新元素大于最小值时才插入
            if item[0] > self.peek_min():
                self.pop()
            else:
                return
        
        self.heap.append(item)
        self.size += 1
        self._sift_up(len(self.heap) - 1)
    
    def pop(self) -> Tuple[float, Any]:
        """弹出并返回堆顶元素（最小元素）"""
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
        """查看堆顶元素（最小值），不弹出"""
        if not self.heap:
            raise IndexError("peek from empty heap")
        return self.heap[0][0]
    
    def is_empty(self) -> bool:
        """检查堆是否为空"""
        return len(self.heap) == 0
    
    def __len__(self) -> int:
        """返回堆中元素个数"""
        return len(self.heap)
    
    def __bool__(self) -> bool:
        """堆非空时为True"""
        return len(self.heap) > 0
    
    def to_sorted_list(self, desc: bool = False) -> List[Tuple[float, Any]]:
        """
        返回排序好的列表
        
        Args:
            desc: 如果True，返回降序列表；否则返回升序列表
        
        Returns:
            排序好的元组列表
        """
        result = sorted(self.heap, key=lambda x: x[0])
        if desc:
            result.reverse()
        return result
    
    def _sift_up(self, idx: int) -> None:
        """向上调整堆（用于插入后的调整）"""
        parent_idx = (idx - 1) // 2
        while idx > 0 and self.heap[idx][0] < self.heap[parent_idx][0]:
            self.heap[idx], self.heap[parent_idx] = self.heap[parent_idx], self.heap[idx]
            idx = parent_idx
            parent_idx = (idx - 1) // 2
    
    def _sift_down(self, idx: int) -> None:
        """向下调整堆（用于弹出后的调整）"""
        while True:
            smallest = idx
            left_child = 2 * idx + 1
            right_child = 2 * idx + 2
            
            if left_child < len(self.heap) and self.heap[left_child][0] < self.heap[smallest][0]:
                smallest = left_child
            
            if right_child < len(self.heap) and self.heap[right_child][0] < self.heap[smallest][0]:
                smallest = right_child
            
            if smallest == idx:
                break
            
            self.heap[idx], self.heap[smallest] = self.heap[smallest], self.heap[idx]
            idx = smallest
    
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
