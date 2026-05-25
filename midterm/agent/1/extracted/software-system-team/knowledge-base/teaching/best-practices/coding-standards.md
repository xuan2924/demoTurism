# 编码规范

## 命名规范

### Python命名规范

```python
# 变量名：使用小写字母和下划线（snake_case）
user_name = "张三"
max_retry_count = 3
is_active = True

# 函数名：使用小写字母和下划线（snake_case）
def get_user_info():
    pass

def calculate_total_price():
    pass

# 类名：使用大驼峰命名法（PascalCase）
class UserProfile:
    pass

class DatabaseConnection:
    pass

# 常量：使用大写字母和下划线
MAX_CONNECTIONS = 100
DEFAULT_TIMEOUT = 30
API_BASE_URL = "https://api.example.com"

# 私有属性：使用单下划线前缀
class MyClass:
    def __init__(self):
        self._private_var = "私有变量"
        self.__mangled_var = "名称修饰变量"
```

### JavaScript命名规范

```javascript
// 变量名：使用小驼峰命名法（camelCase）
let userName = "张三";
let maxRetryCount = 3;
let isActive = true;

// 函数名：使用小驼峰命名法（camelCase）
function getUserInfo() {
    // ...
}

function calculateTotalPrice() {
    // ...
}

// 类名：使用大驼峰命名法（PascalCase）
class UserProfile {
    // ...
}

class DatabaseConnection {
    // ...
}

// 常量：使用大写字母和下划线
const MAX_CONNECTIONS = 100;
const DEFAULT_TIMEOUT = 30;
const API_BASE_URL = "https://api.example.com";

// 私有属性：使用#前缀（ES2022）
class MyClass {
    #privateVar = "私有变量";
}
```

## 代码格式化

### Python格式化

```python
# 使用4个空格缩进（不要使用Tab）
def my_function():
    if condition:
        do_something()
        do_something_else()

# 行长度限制：79个字符（PEP 8建议）
long_variable_name = some_function(
    argument_one,
    argument_two,
    argument_three
)

# 空行规范
# - 顶层函数和类之间：2个空行
# - 类内方法之间：1个空行
# - 函数内逻辑块之间：1个空行

# 导入规范
# 标准库导入
import os
import sys

# 第三方库导入
import flask
import requests

# 本地导入
from mypackage import mymodule
from . import local_module
```

### JavaScript格式化

```javascript
// 使用2个空格缩进（或4个空格，根据项目规范）
function myFunction() {
  if (condition) {
    doSomething();
    doSomethingElse();
  }
}

// 行长度限制：80-100个字符
const longVariableName = someFunction(
  argumentOne,
  argumentTwo,
  argumentThree
);

// 分号：始终使用分号
const name = "张三";
const age = 25;

// 引号：使用单引号
const message = 'Hello, World!';

// 尾逗号：使用尾逗号
const obj = {
  name: "张三",
  age: 25,
};

const arr = [
  "苹果",
  "香蕉",
  "橙子",
];
```

## 注释规范

### Python注释

```python
# 单行注释
x = x + 1  # 计数器加1

# 多行注释
"""
这是一个多行注释
用于详细说明复杂的逻辑
"""

# 文档字符串（Docstring）
def calculate_area(radius):
    """
    计算圆的面积

    Args:
        radius (float): 圆的半径

    Returns:
        float: 圆的面积

    Raises:
        ValueError: 如果半径为负数

    Example:
        >>> calculate_area(5)
        78.53975
    """
    if radius < 0:
        raise ValueError("半径不能为负数")
    return 3.14159 * radius ** 2


class User:
    """
    用户类

    Attributes:
        name (str): 用户名
        age (int): 年龄
        email (str): 邮箱地址
    """

    def __init__(self, name, age, email):
        """
        初始化用户

        Args:
            name (str): 用户名
            age (int): 年龄
            email (str): 邮箱地址
        """
        self.name = name
        self.age = age
        self.email = email
```

### JavaScript注释

```javascript
// 单行注释
let x = x + 1;  // 计数器加1

/**
 * 多行注释
 * 用于详细说明复杂的逻辑
 */

/**
 * 计算圆的面积
 * @param {number} radius - 圆的半径
 * @returns {number} 圆的面积
 * @throws {Error} 如果半径为负数
 * @example
 * calculateArea(5); // 返回 78.53975
 */
function calculateArea(radius) {
  if (radius < 0) {
    throw new Error("半径不能为负数");
  }
  return 3.14159 * radius ** 2;
}

/**
 * 用户类
 */
class User {
  /**
   * 创建用户
   * @param {string} name - 用户名
   * @param {number} age - 年龄
   * @param {string} email - 邮箱地址
   */
  constructor(name, age, email) {
    this.name = name;
    this.age = age;
    this.email = email;
  }
}
```

## 代码组织

### Python项目结构

```
my_project/
├── README.md
├── requirements.txt
├── setup.py
├── my_package/
│   ├── __init__.py
│   ├── module1.py
│   ├── module2.py
│   └── sub_package/
│       ├── __init__.py
│       └── module3.py
├── tests/
│   ├── __init__.py
│   ├── test_module1.py
│   └── test_module2.py
└── docs/
    └── api.md
```

### JavaScript项目结构

```
my-project/
├── README.md
├── package.json
├── src/
│   ├── index.js
│   ├── components/
│   │   ├── Header.jsx
│   │   └── Footer.jsx
│   ├── utils/
│   │   └── helpers.js
│   └── styles/
│       └── main.css
├── tests/
│   ├── Header.test.js
│   └── Footer.test.js
└── docs/
    └── api.md
```

## 最佳实践

1. **保持简单**：代码应该简单易懂
2. **避免重复**：遵循DRY原则（Don't Repeat Yourself）
3. **单一职责**：每个函数/类只做一件事
4. **有意义的命名**：变量名应该描述其用途
5. **注释解释为什么**：代码解释做什么，注释解释为什么
6. **保持一致性**：在整个项目中保持一致的风格
