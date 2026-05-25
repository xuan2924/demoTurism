# 设计模式指南

## 创建型模式

### 单例模式 (Singleton)
确保一个类只有一个实例，并提供全局访问点。

**适用场景：**
- 数据库连接池
- 配置管理器
- 日志记录器

**实现要点：**
- 控制实例化过程
- 提供全局访问点
- 注意线程安全问题

### 工厂方法模式 (Factory Method)
定义创建对象的接口，让子类决定实例化哪个类。

**适用场景：**
- 对象创建逻辑复杂
- 需要根据条件创建不同对象
- 解耦对象创建和使用

**优点：**
- 符合开闭原则
- 避免创建者和具体产品的耦合

### 抽象工厂模式 (Abstract Factory)
创建一系列相关对象的接口，无需指定具体类。

**适用场景：**
- 需要创建一组相关产品
- 系统需要独立于产品的创建和组合
- 需要提供产品类库

### 建造者模式 (Builder)
将复杂对象的构建与其表示分离。

**适用场景：**
- 对象有很多可选参数
- 需要创建不同表示的复杂对象
- 构建过程需要多个步骤

```python
class QueryBuilder:
    def __init__(self):
        self._table = None
        self._conditions = []
        self._order_by = None
        self._limit = None

    def table(self, table):
        self._table = table
        return self

    def where(self, condition):
        self._conditions.append(condition)
        return self

    def order_by(self, field, desc=False):
        self._order_by = (field, desc)
        return self

    def limit(self, count):
        self._limit = count
        return self

    def build(self):
        query = f"SELECT * FROM {self._table}"
        if self._conditions:
            query += " WHERE " + " AND ".join(self._conditions)
        if self._order_by:
            field, desc = self._order_by
            query += f" ORDER BY {field} {'DESC' if desc else 'ASC'}"
        if self._limit:
            query += f" LIMIT {self._limit}"
        return query

# 使用
query = (QueryBuilder()
    .table("users")
    .where("age > 18")
    .where("status = 'active'")
    .order_by("created_at", desc=True)
    .limit(10)
    .build())
```

## 结构型模式

### 适配器模式 (Adapter)
将一个类的接口转换成客户端期望的另一个接口。

**适用场景：**
- 使用第三方库，但接口不匹配
- 需要复用现有类，但接口不兼容

```python
class OldPaymentSystem:
    def process_payment(self, amount):
        return f"Processed ${amount} via old system"

class NewPaymentSystem:
    def make_payment(self, amount, currency="USD"):
        return f"Processed {amount} {currency} via new system"

class PaymentAdapter:
    def __init__(self, new_system):
        self.new_system = new_system

    def process_payment(self, amount):
        return self.new_system.make_payment(amount)

# 使用
new_system = NewPaymentSystem()
adapter = PaymentAdapter(new_system)
adapter.process_payment(100)
```

### 装饰器模式 (Decorator)
动态地给对象添加额外职责。

**适用场景：**
- 日志记录
- 性能监控
- 权限验证
- 缓存

### 代理模式 (Proxy)
为另一个对象提供代理以控制访问。

**适用场景：**
- 延迟初始化（虚拟代理）
- 访问控制（保护代理）
- 缓存（缓存代理）
- 日志记录

### 外观模式 (Facade)
为子系统提供统一的高层接口。

**适用场景：**
- 简化复杂子系统的使用
- 提供统一入口
- 解耦客户端和子系统

```python
class OrderFacade:
    def __init__(self):
        self.inventory = InventoryService()
        self.payment = PaymentService()
        self.shipping = ShippingService()
        self.notification = NotificationService()

    def place_order(self, user_id, product_id, quantity):
        # 1. 检查库存
        if not self.inventory.check_stock(product_id, quantity):
            return {"error": "库存不足"}

        # 2. 处理支付
        payment_result = self.payment.process(user_id, product_id, quantity)
        if not payment_result["success"]:
            return {"error": "支付失败"}

        # 3. 创建发货单
        shipping = self.shipping.create_shipment(user_id, product_id)

        # 4. 发送通知
        self.notification.send_confirmation(user_id, shipping["tracking_id"])

        return {"success": True, "tracking_id": shipping["tracking_id"]}
```

## 行为型模式

### 观察者模式 (Observer)
定义对象间一对多的依赖关系。

**适用场景：**
- 事件处理系统
- 消息通知
- 状态变更通知

### 策略模式 (Strategy)
定义一系列算法，使它们可以互相替换。

**适用场景：**
- 多种算法可替换
- 避免大量条件语句
- 运行时切换算法

### 命令模式 (Command)
将请求封装为对象。

**适用场景：**
- 撤销/重做功能
- 操作队列
- 宏命令

```python
class Command:
    def execute(self):
        pass

    def undo(self):
        pass

class TextEditor:
    def __init__(self):
        self.content = ""

    def insert(self, text, position):
        self.content = self.content[:position] + text + self.content[position:]

    def delete(self, position, length):
        deleted = self.content[position:position + length]
        self.content = self.content[:position] + self.content[position + length:]
        return deleted

class InsertCommand(Command):
    def __init__(self, editor, text, position):
        self.editor = editor
        self.text = text
        self.position = position

    def execute(self):
        self.editor.insert(self.text, self.position)

    def undo(self):
        self.editor.delete(self.position, len(self.text))

class CommandManager:
    def __init__(self):
        self.history = []

    def execute(self, command):
        command.execute()
        self.history.append(command)

    def undo(self):
        if self.history:
            command = self.history.pop()
            command.undo()
```

### 迭代器模式 (Iterator)
提供一种方法顺序访问集合中的元素，而不暴露内部表示。

### 模板方法模式 (Template Method)
定义算法骨架，将某些步骤延迟到子类。

**适用场景：**
- 算法有固定步骤，但某些步骤可变
- 多个类有相似的算法结构
