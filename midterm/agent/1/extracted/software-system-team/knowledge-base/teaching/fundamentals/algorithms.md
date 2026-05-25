# 算法基础

## 排序算法

### 冒泡排序

冒泡排序是最简单的排序算法之一，通过重复遍历列表，比较相邻元素并交换位置。

```python
def bubble_sort(arr):
    """
    冒泡排序
    时间复杂度: O(n²)
    空间复杂度: O(1)
    """
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr


# 使用示例
numbers = [64, 34, 25, 12, 22, 11, 90]
sorted_numbers = bubble_sort(numbers)
print(sorted_numbers)  # 输出: [11, 12, 22, 25, 34, 64, 90]
```

### 快速排序

快速排序是一种高效的排序算法，使用分治策略。

```python
def quick_sort(arr):
    """
    快速排序
    时间复杂度: O(n log n) 平均, O(n²) 最坏
    空间复杂度: O(log n)
    """
    if len(arr) <= 1:
        return arr

    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]

    return quick_sort(left) + middle + quick_sort(right)


# 使用示例
numbers = [64, 34, 25, 12, 22, 11, 90]
sorted_numbers = quick_sort(numbers)
print(sorted_numbers)  # 输出: [11, 12, 22, 25, 34, 64, 90]
```

## 搜索算法

### 线性搜索

线性搜索是最简单的搜索算法，逐个检查每个元素。

```python
def linear_search(arr, target):
    """
    线性搜索
    时间复杂度: O(n)
    """
    for i in range(len(arr)):
        if arr[i] == target:
            return i
    return -1


# 使用示例
numbers = [2, 3, 4, 10, 40]
target = 10
result = linear_search(numbers, target)
print(f"元素 {target} 在索引 {result} 处")  # 输出: 元素 10 在索引 3 处
```

### 二分搜索

二分搜索是一种高效的搜索算法，要求数组已排序。

```python
def binary_search(arr, target):
    """
    二分搜索
    时间复杂度: O(log n)
    前提: 数组必须已排序
    """
    left, right = 0, len(arr) - 1

    while left <= right:
        mid = (left + right) // 2

        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1

    return -1


# 使用示例
numbers = [2, 3, 4, 10, 40]
target = 10
result = binary_search(numbers, target)
print(f"元素 {target} 在索引 {result} 处")  # 输出: 元素 10 在索引 3 处
```

## 递归算法

### 阶乘

```python
def factorial(n):
    """
    计算阶乘
    时间复杂度: O(n)
    空间复杂度: O(n) - 递归调用栈
    """
    if n == 0 or n == 1:
        return 1
    return n * factorial(n - 1)


# 使用示例
print(factorial(5))  # 输出: 120 (5! = 5*4*3*2*1 = 120)
```

### 斐波那契数列

```python
def fibonacci(n):
    """
    计算斐波那契数列第n项
    时间复杂度: O(2^n) - 朴素递归
    """
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    return fibonacci(n - 1) + fibonacci(n - 2)


# 使用示例
for i in range(10):
    print(fibonacci(i), end=" ")  # 输出: 0 1 1 2 3 5 8 13 21 34
print()


# 优化版本：使用记忆化
def fibonacci_memo(n, memo={}):
    """
    记忆化斐波那契
    时间复杂度: O(n)
    """
    if n in memo:
        return memo[n]
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    memo[n] = fibonacci_memo(n - 1, memo) + fibonacci_memo(n - 2, memo)
    return memo[n]


# 使用示例
print(fibonacci_memo(50))  # 输出: 12586269025
```

## 算法复杂度

### 时间复杂度

时间复杂度表示算法执行时间与输入规模的关系：

- **O(1)**: 常数时间 - 哈希表查找
- **O(log n)**: 对数时间 - 二分搜索
- **O(n)**: 线性时间 - 线性搜索
- **O(n log n)**: 线性对数时间 - 快速排序
- **O(n²)**: 平方时间 - 冒泡排序
- **O(2^n)**: 指数时间 - 朴素递归斐波那契

### 空间复杂度

空间复杂度表示算法所需额外空间与输入规模的关系：

- **O(1)**: 常数空间 - 原地排序
- **O(n)**: 线性空间 - 需要额外数组
- **O(log n)**: 对数空间 - 递归调用栈

## 练习题

1. 实现归并排序算法
2. 实现插入排序算法
3. 使用递归实现汉诺塔问题
4. 实现一个简单的哈希表
