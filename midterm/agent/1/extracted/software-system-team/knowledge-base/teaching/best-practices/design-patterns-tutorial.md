# 设计模式教程

## 创建型模式

### 单例模式（Singleton）

单例模式确保一个类只有一个实例，并提供一个全局访问点。

```python
class Singleton:
    """单例模式实现"""
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, value=None):
        if not hasattr(self, '_initialized'):
            self.value = value
            self._initialized = True


# 使用示例
singleton1 = Singleton("第一次")
singleton2 = Singleton("第二次")

print(singleton1.value)  # 输出: 第一次
print(singleton2.value)  # 输出: 第一次
print(singleton1 is singleton2)  # 输出: True
```

### 工厂模式（Factory）

工厂模式提供一个创建对象的接口，让子类决定实例化哪个类。

```python
from abc import ABC, abstractmethod

class Animal(ABC):
    """动物抽象基类"""
    @abstractmethod
    def speak(self):
        pass

class Dog(Animal):
    """狗类"""
    def speak(self):
        return "汪汪！"

class Cat(Animal):
    """猫类"""
    def speak(self):
        return "喵喵！"

class AnimalFactory:
    """动物工厂"""
    @staticmethod
    def create_animal(animal_type):
        if animal_type == "dog":
            return Dog()
        elif animal_type == "cat":
            return Cat()
        else:
            raise ValueError(f"未知的动物类型: {animal_type}")


# 使用示例
factory = AnimalFactory()
dog = factory.create_animal("dog")
cat = factory.create_animal("cat")

print(dog.speak())  # 输出: 汪汪！
print(cat.speak())  # 输出: 喵喵！
```

## 结构型模式

### 适配器模式（Adapter）

适配器模式将一个类的接口转换成客户希望的另一个接口。

```python
class EuropeanSocket:
    """欧洲插座"""
    def voltage(self):
        return 230

    def live(self):
        return 1

    def neutral(self):
        return -1

class AmericanSocket:
    """美国插座"""
    def voltage(self):
        return 120

    def live(self):
        return 1

    def neutral(self):
        return -1

class Adapter:
    """适配器：将美国插座适配到欧洲插座"""
    def __init__(self, american_socket):
        self.american_socket = american_socket

    def voltage(self):
        return self.american_socket.voltage()

    def live(self):
        return self.american_socket.live()

    def neutral(self):
        return self.american_socket.neutral()


# 使用示例
american_socket = AmericanSocket()
adapter = Adapter(american_socket)

print(f"电压: {adapter.voltage()}V")  # 输出: 电压: 120V
```

### 装饰器模式（Decorator）

装饰器模式动态地给对象添加额外的职责。

```python
from functools import wraps

def log_execution(func):
    """记录执行日志的装饰器"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"执行函数: {func.__name__}")
        result = func(*args, **kwargs)
        print(f"函数 {func.__name__} 执行完成")
        return result
    return wrapper

def validate_input(func):
    """验证输入的装饰器"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        for arg in args:
            if isinstance(arg, (int, float)) and arg < 0:
                raise ValueError("输入不能为负数")
        return func(*args, **kwargs)
    return wrapper


# 使用示例
@log_execution
@validate_input
def calculate_square(number):
    """计算平方"""
    return number ** 2

result = calculate_square(5)
print(f"结果: {result}")

# 输出:
# 执行函数: calculate_square
# 函数 calculate_square 执行完成
# 结果: 25
```

## 行为型模式

### 观察者模式（Observer）

观察者模式定义对象间的一对多依赖关系，当一个对象改变状态时，所有依赖者都会收到通知。

```python
class Subject:
    """主题类"""
    def __init__(self):
        self._observers = []

    def attach(self, observer):
        """添加观察者"""
        self._observers.append(observer)

    def detach(self, observer):
        """移除观察者"""
        self._observers.remove(observer)

    def notify(self):
        """通知所有观察者"""
        for observer in self._observers:
            observer.update(self)

class Observer:
    """观察者基类"""
    def update(self, subject):
        pass

class ConcreteObserver(Observer):
    """具体观察者"""
    def __init__(self, name):
        self.name = name

    def update(self, subject):
        print(f"{self.name} 收到通知: {subject.state}")


# 使用示例
subject = Subject()

observer1 = ConcreteObserver("观察者1")
observer2 = ConcreteObserver("观察者2")

subject.attach(observer1)
subject.attach(observer2)

subject.state = "状态已更新"
subject.notify()

# 输出:
# 观察者1 收到通知: 状态已更新
# 观察者2 收到通知: 状态已更新
```

### 策略模式（Strategy）

策略模式定义一系列算法，把它们一个个封装起来，并且使它们可互相替换。

```python
from abc import ABC, abstractmethod

class PaymentStrategy(ABC):
    """支付策略抽象基类"""
    @abstractmethod
    def pay(self, amount):
        pass

class CreditCardPayment(PaymentStrategy):
    """信用卡支付"""
    def __init__(self, card_number):
        self.card_number = card_number

    def pay(self, amount):
        print(f"使用信用卡 {self.card_number} 支付 {amount} 元")

class AlipayPayment(PaymentStrategy):
    """支付宝支付"""
    def __init__(self, account):
        self.account = account

    def pay(self, amount):
        print(f"使用支付宝 {self.account} 支付 {amount} 元")

class WechatPayment(PaymentStrategy):
    """微信支付"""
    def __init__(self, account):
        self.account = account

    def pay(self, amount):
        print(f"使用微信 {self.account} 支付 {amount} 元")

class ShoppingCart:
    """购物车"""
    def __init__(self):
        self.items = []
        self.payment_strategy = None

    def set_payment_strategy(self, strategy):
        """设置支付策略"""
        self.payment_strategy = strategy

    def add_item(self, item, price):
        """添加商品"""
        self.items.append({'item': item, 'price': price})

    def checkout(self):
        """结算"""
        total = sum(item['price'] for item in self.items)
        if self.payment_strategy:
            self.payment_strategy.pay(total)
        else:
            print("请先选择支付方式")


# 使用示例
cart = ShoppingCart()
cart.add_item("苹果", 10)
cart.add_item("香蕉", 5)

# 使用信用卡支付
cart.set_payment_strategy(CreditCardPayment("1234-5678-9012-3456"))
cart.checkout()

# 使用支付宝支付
cart.set_payment_strategy(AlipayPayment("user@example.com"))
cart.checkout()
```

## 设计原则

### SOLID原则

1. **单一职责原则（SRP）**：一个类应该只有一个引起它变化的原因
2. **开闭原则（OCP）**：对扩展开放，对修改关闭
3. **里氏替换原则（LSP）**：子类必须能够替换它们的基类
4. **接口隔离原则（ISP）**：客户端不应该依赖它不需要的接口
5. **依赖倒置原则（DIP）**：依赖于抽象，不要依赖于具体

### 示例：遵循SOLID原则

```python
from abc import ABC, abstractmethod

# 单一职责原则
class User:
    """用户类只负责用户数据"""
    def __init__(self, name, email):
        self.name = name
        self.email = email

class UserRepository:
    """用户仓库只负责用户数据的存储"""
    def save(self, user):
        # 保存用户到数据库
        pass

    def find_by_email(self, email):
        # 根据邮箱查找用户
        pass

# 开闭原则
class Shape(ABC):
    """形状抽象基类"""
    @abstractmethod
    def area(self):
        pass

class Circle(Shape):
    """圆形"""
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return 3.14159 * self.radius ** 2

class Rectangle(Shape):
    """矩形"""
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

# 可以轻松添加新的形状，而不需要修改现有代码
class Triangle(Shape):
    """三角形"""
    def __init__(self, base, height):
        self.base = base
        self.height = height

    def area(self):
        return 0.5 * self.base * self.height
```

## 练习题

1. 实现一个日志记录系统（使用装饰器模式）
2. 实现一个配置管理器（使用单例模式）
3. 实现一个支付系统（使用策略模式）
4. 实现一个事件系统（使用观察者模式）
