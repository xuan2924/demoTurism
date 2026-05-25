# 测试教程

## 单元测试

### Python单元测试

```python
# test_calculator.py
import unittest

class Calculator:
    """计算器类"""
    def add(self, a, b):
        return a + b

    def subtract(self, a, b):
        return a - b

    def multiply(self, a, b):
        return a * b

    def divide(self, a, b):
        if b == 0:
            raise ValueError("除数不能为零")
        return a / b

class TestCalculator(unittest.TestCase):
    """计算器测试类"""
    def setUp(self):
        """测试前准备"""
        self.calc = Calculator()

    def test_add(self):
        """测试加法"""
        self.assertEqual(self.calc.add(1, 2), 3)
        self.assertEqual(self.calc.add(-1, 1), 0)
        self.assertEqual(self.calc.add(0, 0), 0)

    def test_subtract(self):
        """测试减法"""
        self.assertEqual(self.calc.subtract(5, 3), 2)
        self.assertEqual(self.calc.subtract(3, 5), -2)

    def test_multiply(self):
        """测试乘法"""
        self.assertEqual(self.calc.multiply(2, 3), 6)
        self.assertEqual(self.calc.multiply(-2, 3), -6)

    def test_divide(self):
        """测试除法"""
        self.assertEqual(self.calc.divide(6, 2), 3)
        self.assertEqual(self.calc.divide(5, 2), 2.5)

    def test_divide_by_zero(self):
        """测试除以零"""
        with self.assertRaises(ValueError):
            self.calc.divide(1, 0)

if __name__ == '__main__':
    unittest.main()
```

### JavaScript单元测试

```javascript
// calculator.test.js
const { expect } = require('chai');
const Calculator = require('./calculator');

describe('Calculator', () => {
    let calculator;

    beforeEach(() => {
        calculator = new Calculator();
    });

    describe('add', () => {
        it('应该正确相加两个正数', () => {
            expect(calculator.add(1, 2)).to.equal(3);
        });

        it('应该正确相加负数', () => {
            expect(calculator.add(-1, 1)).to.equal(0);
        });

        it('应该正确相加零', () => {
            expect(calculator.add(0, 0)).to.equal(0);
        });
    });

    describe('subtract', () => {
        it('应该正确相减', () => {
            expect(calculator.subtract(5, 3)).to.equal(2);
        });

        it('应该正确处理负数结果', () => {
            expect(calculator.subtract(3, 5)).to.equal(-2);
        });
    });

    describe('divide', () => {
        it('应该正确相除', () => {
            expect(calculator.divide(6, 2)).to.equal(3);
        });

        it('应该抛出除以零的错误', () => {
            expect(() => calculator.divide(1, 0)).to.throw('除数不能为零');
        });
    });
});
```

## 测试驱动开发（TDD）

### TDD循环

1. **红**：编写一个失败的测试
2. **绿**：编写最少的代码使测试通过
3. **重构**：改进代码，保持测试通过

### TDD示例

```python
# 步骤1：编写失败的测试
def test_fizzbuzz():
    assert fizzbuzz(1) == "1"
    assert fizzbuzz(3) == "Fizz"
    assert fizzbuzz(5) == "Buzz"
    assert fizzbuzz(15) == "FizzBuzz"

# 步骤2：编写最少的代码使测试通过
def fizzbuzz(number):
    if number % 15 == 0:
        return "FizzBuzz"
    elif number % 3 == 0:
        return "Fizz"
    elif number % 5 == 0:
        return "Buzz"
    else:
        return str(number)

# 步骤3：重构代码
def fizzbuzz(number):
    result = ""
    if number % 3 == 0:
        result += "Fizz"
    if number % 5 == 0:
        result += "Buzz"
    return result or str(number)
```

## 集成测试

### Flask集成测试

```python
# test_app.py
import pytest
from app import app, db, User

@pytest.fixture
def client():
    """测试客户端"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

@pytest.fixture
def init_database():
    """初始化测试数据库"""
    user = User(username='testuser', email='test@example.com')
    db.session.add(user)
    db.session.commit()

def test_get_users(client, init_database):
    """测试获取用户列表"""
    response = client.get('/api/users')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['users']) == 1

def test_create_user(client):
    """测试创建用户"""
    response = client.post('/api/users', json={
        'username': 'newuser',
        'email': 'new@example.com'
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data['username'] == 'newuser'

def test_user_not_found(client):
    """测试用户不存在"""
    response = client.get('/api/users/999')
    assert response.status_code == 404
```

## 测试覆盖率

### Python测试覆盖率

```bash
# 安装coverage
pip install coverage

# 运行测试并生成覆盖率报告
coverage run -m pytest

# 生成HTML报告
coverage html

# 查看覆盖率
coverage report

# 输出示例:
# Name                    Stmts   Miss  Cover
# -------------------------------------------
# app.py                     50     10    80%
# models.py                  30      5    83%
# -------------------------------------------
# TOTAL                      80     15    81%
```

### JavaScript测试覆盖率

```bash
# 使用nyc（Istanbul的命令行界面）
npm install --save-dev nyc

# 运行测试并生成覆盖率报告
nyc mocha

# 生成HTML报告
nyc report --reporter=html

# 查看覆盖率
nyc report

# 输出示例:
# ----------|---------|----------|---------|---------|
# File      | % Stmts | % Branch | % Funcs | % Lines |
# ----------|---------|----------|---------|---------|
# All files |   85.71 |    66.67 |   88.89 |   85.71 |
# calc.js   |   85.71 |    66.67 |   88.89 |   85.71 |
# ----------|---------|----------|---------|---------|
```

## 测试最佳实践

### 1. 测试命名规范

```python
# Python: test_功能_场景_预期结果
def test_calculator_add_positive_numbers():
    """测试正数加法"""
    pass

def test_calculator_divide_by_zero_raises_error():
    """测试除以零抛出错误"""
    pass

# JavaScript: describe + it
describe('Calculator', () => {
    it('应该正确相加两个正数', () => {
        // ...
    });

    it('应该在除以零时抛出错误', () => {
        // ...
    });
});
```

### 2. 测试独立性

```python
# 好的做法：每个测试独立
def test_user_creation():
    user = User("张三", 25)
    assert user.name == "张三"

def test_user_age():
    user = User("张三", 25)
    assert user.age == 25

# 不好的做法：测试之间有依赖
def test_create_user():
    global user
    user = User("张三", 25)

def test_user_name():
    assert user.name == "张三"  # 依赖上一个测试
```

### 3. 测试覆盖率目标

- **语句覆盖率**：80%以上
- **分支覆盖率**：70%以上
- **函数覆盖率**：90%以上
- **关键业务逻辑**：100%覆盖

### 4. 测试金字塔

```
        /\
       /  \  E2E测试（少量）
      /----\
     /      \  集成测试（适量）
    /--------\
   /          \  单元测试（大量）
  /------------\
```

## 练习题

1. 为一个简单的购物车编写单元测试
2. 使用TDD方法实现一个字符串处理工具
3. 为Flask API编写集成测试
4. 提高现有代码的测试覆盖率到80%以上
