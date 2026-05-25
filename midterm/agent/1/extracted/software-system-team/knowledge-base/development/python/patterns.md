# Python 设计模式

## 单例模式 (Singleton)

确保一个类只有一个实例，并提供全局访问点。

```python
class Singleton:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

# 使用示例
class DatabaseConnection(Singleton):
    def __init__(self):
        if not hasattr(self, 'connected'):
            self.connected = True
            print("数据库连接已建立")

db1 = DatabaseConnection()
db2 = DatabaseConnection()
assert db1 is db2  # True，同一个实例
```

**适用场景：** 数据库连接池、配置管理器、日志记录器

**注意事项：**
- 使用 `__new__` 而非 `__init__` 来控制实例创建
- 考虑线程安全问题，可使用装饰器或元类实现
- 单例模式可能导致代码耦合度增加，谨慎使用

## 工厂模式 (Factory)

定义创建对象的接口，让子类决定实例化哪个类。

```python
from abc import ABC, abstractmethod

class Animal(ABC):
    @abstractmethod
    def speak(self):
        pass

class Dog(Animal):
    def speak(self):
        return "汪汪！"

class Cat(Animal):
    def speak(self):
        return "喵喵！"

class AnimalFactory:
    @staticmethod
    def create_animal(animal_type):
        animals = {
            "dog": Dog,
            "cat": Cat,
        }
        if animal_type not in animals:
            raise ValueError(f"未知的动物类型: {animal_type}")
        return animals[animal_type]()

# 使用示例
factory = AnimalFactory()
dog = factory.create_animal("dog")
print(dog.speak())  # 输出: 汪汪！
```

**适用场景：** 对象创建逻辑复杂、需要根据条件创建不同对象、解耦对象创建和使用

**变体：**
- 简单工厂：使用静态方法创建对象
- 工厂方法：通过继承实现，每个子类负责创建一种产品
- 抽象工厂：创建一系列相关对象

## 观察者模式 (Observer)

定义对象间一对多的依赖关系，当一个对象状态改变时，所有依赖者都会收到通知。

```python
class EventEmitter:
    def __init__(self):
        self._listeners = {}

    def on(self, event, callback):
        """注册事件监听器"""
        if event not in self._listeners:
            self._listeners[event] = []
        self._listeners[event].append(callback)

    def emit(self, event, *args, **kwargs):
        """触发事件"""
        if event in self._listeners:
            for callback in self._listeners[event]:
                callback(*args, **kwargs)

    def off(self, event, callback):
        """移除事件监听器"""
        if event in self._listeners:
            self._listeners[event].remove(callback)

# 使用示例
emitter = EventEmitter()
emitter.on("data_received", lambda data: print(f"收到数据: {data}"))
emitter.emit("data_received", {"key": "value"})
```

**适用场景：** 事件处理系统、GUI编程、消息通知、状态变更通知

**优点：** 松耦合、支持广播通信、易于扩展

## 装饰器模式 (Decorator)

动态地给对象添加额外职责，比继承更灵活。

```python
import functools
import time

def timer(func):
    """计时装饰器"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"{func.__name__} 执行时间: {end - start:.4f}秒")
        return result
    return wrapper

def retry(max_attempts=3):
    """重试装饰器"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts - 1:
                        raise
                    print(f"重试 {attempt + 1}/{max_attempts}: {e}")
        return wrapper
    return decorator

# 使用示例
@timer
@retry(max_attempts=3)
def fetch_data(url):
    # 模拟网络请求
    time.sleep(1)
    return {"data": "example"}
```

**适用场景：** 日志记录、性能监控、权限验证、缓存、重试机制

## 策略模式 (Strategy)

定义一系列算法，把它们一个个封装起来，使它们可以互相替换。

```python
from abc import ABC, abstractmethod

class SortStrategy(ABC):
    @abstractmethod
    def sort(self, data):
        pass

class BubbleSort(SortStrategy):
    def sort(self, data):
        arr = data.copy()
        n = len(arr)
        for i in range(n):
            for j in range(0, n - i - 1):
                if arr[j] > arr[j + 1]:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
        return arr

class QuickSort(SortStrategy):
    def sort(self, data):
        if len(data) <= 1:
            return data
        pivot = data[len(data) // 2]
        left = [x for x in data if x < pivot]
        middle = [x for x in data if x == pivot]
        right = [x for x in data if x > pivot]
        return self.sort(left) + middle + self.sort(right)

class Sorter:
    def __init__(self, strategy: SortStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: SortStrategy):
        self._strategy = strategy

    def sort(self, data):
        return self._strategy.sort(data)

# 使用示例
sorter = Sorter(BubbleSort())
print(sorter.sort([3, 1, 4, 1, 5, 9, 2, 6]))

sorter.set_strategy(QuickSort())
print(sorter.sort([3, 1, 4, 1, 5, 9, 2, 6]))
```

**适用场景：** 多种算法可替换、避免大量条件语句、算法需要在运行时切换
