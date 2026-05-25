# 编码规范指南

## Python 编码规范

### 命名规范

```python
# 模块名：小写字母，下划线分隔
import user_manager
import database_connection

# 类名：大驼峰命名法
class UserManager:
    pass

class DatabaseConnection:
    pass

# 函数和方法：小写字母，下划线分隔
def get_user_by_id(user_id):
    pass

def calculate_total_price(items):
    pass

# 常量：全大写，下划线分隔
MAX_RETRY_COUNT = 3
DEFAULT_TIMEOUT = 30
API_BASE_URL = "https://api.example.com"

# 私有成员：单下划线前缀
class MyClass:
    def __init__(self):
        self._internal_value = 0
        self.public_value = 1

    def _internal_method(self):
        pass
```

### 代码组织

```python
# 1. 标准库导入
import os
import sys
from datetime import datetime

# 2. 第三方库导入
import flask
import requests

# 3. 本地模块导入
from .models import User
from .utils import format_date

# 4. 常量定义
MAX_ITEMS = 100

# 5. 类定义
class MyClass:
    pass

# 6. 函数定义
def my_function():
    pass

# 7. 主程序入口
if __name__ == '__main__':
    main()
```

### 文档字符串

```python
def calculate_discount(price, discount_rate, member_level=None):
    """
    计算商品折扣后的价格。

    Args:
        price (float): 商品原价
        discount_rate (float): 折扣率，范围 0-1
        member_level (str, optional): 会员等级，可选值为
            'gold', 'silver', 'bronze'

    Returns:
        float: 折扣后的价格

    Raises:
        ValueError: 当折扣率不在 0-1 范围内时
        TypeError: 当价格不是数字类型时

    Examples:
        >>> calculate_discount(100, 0.8)
        80.0
        >>> calculate_discount(100, 0.9, 'gold')
        72.0
    """
    if not isinstance(price, (int, float)):
        raise TypeError("价格必须是数字类型")
    if not 0 <= discount_rate <= 1:
        raise ValueError("折扣率必须在 0-1 之间")

    final_price = price * discount_rate

    if member_level == 'gold':
        final_price *= 0.9
    elif member_level == 'silver':
        final_price *= 0.95

    return round(final_price, 2)
```

### 异常处理

```python
# 捕获具体异常，避免裸except
try:
    result = process_data(data)
except FileNotFoundError:
    logger.error("文件未找到")
    return None
except PermissionError:
    logger.error("权限不足")
    return None
except Exception as e:
    logger.error(f"未知错误: {e}")
    raise
```

### PEP 8 关键规则

- 缩进使用4个空格
- 行宽限制在79个字符以内
- 类之间空两行，方法之间空一行
- 运算符两侧加空格
- 逗号后加空格

## JavaScript 编码规范

### 命名规范

```javascript
// 变量和函数：小驼峰命名法
const userName = 'Alice';
const isActive = true;

function getUserById(id) {}
function calculateTotalPrice(items) {}

// 类：大驼峰命名法
class UserManager {}
class DatabaseConnection {}

// 常量：全大写，下划线分隔
const MAX_RETRY_COUNT = 3;
const DEFAULT_TIMEOUT = 30;
const API_BASE_URL = 'https://api.example.com';

// 私有成员：下划线前缀（传统方式）或 # 前缀（ES2022）
class MyClass {
    #privateField = 0;  // ES2022 私有字段
    _conventionalPrivate = 1;  // 传统约定

    #privateMethod() {}
}
```

### 代码组织

```javascript
// 1. 导入
import React from 'react';
import axios from 'axios';
import { formatDate } from './utils';
import User from './models/User';

// 2. 常量
const API_BASE_URL = 'https://api.example.com';

// 3. 辅助函数
function validateEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

// 4. 类定义
class UserService {
    async getUsers() {}
}

// 5. 主要逻辑
export default function App() {}
```

### JSDoc 注释

```javascript
/**
 * 计算商品折扣后的价格
 * @param {number} price - 商品原价
 * @param {number} discountRate - 折扣率，范围 0-1
 * @param {string} [memberLevel] - 会员等级，可选值为
 *     'gold', 'silver', 'bronze'
 * @returns {number} 折扣后的价格
 * @throws {Error} 当折扣率不在 0-1 范围内时
 *
 * @example
 * calculateDiscount(100, 0.8); // 返回 80
 * calculateDiscount(100, 0.9, 'gold'); // 返回 72
 */
function calculateDiscount(price, discountRate, memberLevel) {
    if (discountRate < 0 || discountRate > 1) {
        throw new Error('折扣率必须在 0-1 之间');
    }

    let finalPrice = price * discountRate;

    if (memberLevel === 'gold') {
        finalPrice *= 0.9;
    } else if (memberLevel === 'silver') {
        finalPrice *= 0.95;
    }

    return Math.round(finalPrice * 100) / 100;
}
```

### 错误处理

```javascript
// 使用 try-catch 处理异步错误
async function fetchUsers() {
    try {
        const response = await fetch('/api/users');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('获取用户失败:', error);
        throw error;  // 重新抛出或返回默认值
    }
}

// Promise 链式调用
fetchUsers()
    .then(users => console.log(users))
    .catch(error => console.error(error))
    .finally(() => console.log('请求完成'));
```

### ES6+ 最佳实践

```javascript
// 使用 const 和 let，避免 var
const API_URL = 'https://api.example.com';
let currentUser = null;

// 使用解构赋值
const { name, age, email } = user;
const [first, second, ...rest] = array;

// 使用箭头函数
const double = x => x * 2;
const users = items.map(item => item.name);

// 使用模板字符串
const message = `Hello, ${name}!`;

// 使用可选链和空值合并
const city = user?.address?.city ?? 'Unknown';
```

## 通用编码原则

### DRY (Don't Repeat Yourself)
避免代码重复，提取公共逻辑为函数或模块。

### KISS (Keep It Simple, Stupid)
保持代码简单，避免过度设计。

### 单一职责原则
每个函数、类、模块只负责一件事。

### 早返回原则
```python
# 不推荐
def process_user(user):
    if user:
        if user.is_active:
            if user.has_permission:
                return do_something(user)
    return None

# 推荐
def process_user(user):
    if not user:
        return None
    if not user.is_active:
        return None
    if not user.has_permission:
        return None
    return do_something(user)
```
