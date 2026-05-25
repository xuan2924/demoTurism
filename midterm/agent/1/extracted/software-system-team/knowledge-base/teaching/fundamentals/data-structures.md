# 数据结构

## 数组（列表）

数组是最基础的数据结构，用于存储相同类型的元素。

### Python列表操作

```python
# 创建列表
numbers = [1, 2, 3, 4, 5]
fruits = ["苹果", "香蕉", "橙子"]

# 访问元素
print(numbers[0])      # 输出: 1
print(numbers[-1])     # 输出: 5（最后一个元素）
print(numbers[1:3])    # 输出: [2, 3]（切片）

# 修改元素
numbers[0] = 10
print(numbers)         # 输出: [10, 2, 3, 4, 5]

# 添加元素
numbers.append(6)          # 末尾添加
numbers.insert(0, 0)       # 指定位置添加
numbers.extend([7, 8, 9])  # 批量添加

# 删除元素
numbers.remove(5)      # 删除指定值
numbers.pop()          # 删除末尾元素
numbers.pop(0)         # 删除指定位置元素
del numbers[0]         # 删除指定位置元素

# 遍历列表
for num in numbers:
    print(num)

# 列表推导式
squares = [x**2 for x in range(10)]
even_numbers = [x for x in range(20) if x % 2 == 0]
```

## 栈（Stack）

栈是一种后进先出（LIFO）的数据结构。

### Python实现

```python
class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        """入栈"""
        self.items.append(item)

    def pop(self):
        """出栈"""
        if not self.is_empty():
            return self.items.pop()
        return None

    def peek(self):
        """查看栈顶元素"""
        if not self.is_empty():
            return self.items[-1]
        return None

    def is_empty(self):
        """判断栈是否为空"""
        return len(self.items) == 0

    def size(self):
        """获取栈的大小"""
        return len(self.items)


# 使用示例
stack = Stack()
stack.push(1)
stack.push(2)
stack.push(3)
print(stack.pop())    # 输出: 3
print(stack.peek())   # 输出: 2
```

## 队列（Queue）

队列是一种先进先出（FIFO）的数据结构。

### Python实现

```python
from collections import deque

class Queue:
    def __init__(self):
        self.items = deque()

    def enqueue(self, item):
        """入队"""
        self.items.append(item)

    def dequeue(self):
        """出队"""
        if not self.is_empty():
            return self.items.popleft()
        return None

    def front(self):
        """查看队首元素"""
        if not self.is_empty():
            return self.items[0]
        return None

    def is_empty(self):
        """判断队列是否为空"""
        return len(self.items) == 0

    def size(self):
        """获取队列的大小"""
        return len(self.items)


# 使用示例
queue = Queue()
queue.enqueue(1)
queue.enqueue(2)
queue.enqueue(3)
print(queue.dequeue())  # 输出: 1
print(queue.front())    # 输出: 2
```

## 链表（Linked List）

链表是一种动态数据结构，通过指针连接各个节点。

### Python实现

```python
class Node:
    """链表节点"""
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """链表"""
    def __init__(self):
        self.head = None

    def append(self, data):
        """在链表末尾添加节点"""
        new_node = Node(data)
        if not self.head:
            self.head = new_node
            return
        current = self.head
        while current.next:
            current = current.next
        current.next = new_node

    def prepend(self, data):
        """在链表头部添加节点"""
        new_node = Node(data)
        new_node.next = self.head
        self.head = new_node

    def delete(self, data):
        """删除指定数据的节点"""
        if not self.head:
            return
        if self.head.data == data:
            self.head = self.head.next
            return
        current = self.head
        while current.next:
            if current.next.data == data:
                current.next = current.next.next
                return
            current = current.next

    def search(self, data):
        """搜索节点"""
        current = self.head
        while current:
            if current.data == data:
                return True
            current = current.next
        return False

    def display(self):
        """显示链表"""
        elements = []
        current = self.head
        while current:
            elements.append(str(current.data))
            current = current.next
        return " -> ".join(elements)


# 使用示例
linked_list = LinkedList()
linked_list.append(1)
linked_list.append(2)
linked_list.append(3)
print(linked_list.display())  # 输出: 1 -> 2 -> 3
linked_list.delete(2)
print(linked_list.display())  # 输出: 1 -> 3
```

## 树（Tree）

树是一种层次化的数据结构，由节点和边组成。

### Python实现

```python
class TreeNode:
    """树节点"""
    def __init__(self, data):
        self.data = data
        self.children = []
        self.parent = None

    def add_child(self, child):
        """添加子节点"""
        child.parent = self
        self.children.append(child)

    def remove_child(self, child):
        """删除子节点"""
        self.children = [c for c in self.children if c != child]
        child.parent = None

    def get_level(self):
        """获取节点层级"""
        level = 0
        p = self.parent
        while p:
            level += 1
            p = p.parent
        return level

    def print_tree(self):
        """打印树结构"""
        prefix = "  " * self.get_level()
        print(f"{prefix}{self.data}")
        if self.children:
            for child in self.children:
                child.print_tree()


# 使用示例
root = TreeNode("CEO")

cto = TreeNode("CTO")
cfo = TreeNode("CFO")

dev_manager = TreeNode("开发经理")
test_manager = TreeNode("测试经理")

cto.add_child(dev_manager)
cto.add_child(test_manager)

root.add_child(cto)
root.add_child(cfo)

root.print_tree()
# 输出:
# CEO
#   CTO
#     开发经理
#     测试经理
#   CFO
```

## 练习题

1. 使用栈实现一个简单的括号匹配检查器
2. 使用队列实现一个简单的任务调度器
3. 实现一个双向链表
4. 实现二叉树的前序、中序、后序遍历
