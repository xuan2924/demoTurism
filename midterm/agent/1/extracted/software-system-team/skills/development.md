# 代码开发与调试skill

## 职责

本skill负责软件开发过程中的代码开发与调试工作，包括：

1. **代码框架生成**：根据项目类型和语言生成项目模板
2. **代码调试**：分析代码错误并提供调试建议

## 使用方式

### 生成代码框架

```python
from skills.development import generate_code_framework

# 生成Python Web API项目
result = generate_code_framework("web_api", "python")
# 返回: {"main.py": "...", "requirements.txt": "..."}

# 生成JavaScript Node.js API项目
result = generate_code_framework("api", "javascript")
# 返回: {"index.js": "...", "package.json": "..."}
```

### 生成Python项目框架

```python
from skills.development import generate_python_framework

# Flask Web API
files = generate_python_framework("web_api")

# CLI 应用
files = generate_python_framework("cli")
```

### 生成JavaScript项目框架

```python
from skills.development import generate_javascript_framework

# Node.js API
files = generate_javascript_framework("api")

# React 应用
files = generate_javascript_framework("react_app")
```

### 调试代码

```python
from skills.development import debug_code

code = "result = 10 / 0"
error_message = "ZeroDivisionError: division by zero"
result = debug_code(code, error_message)
# 返回: {
#     "error_type": "ZeroDivisionError",
#     "suggestions": ["检查除数是否为零", ...],
#     "code_analysis": {"total_lines": 1, ...}
# }
```

## 知识库内容

### python/patterns.md
- 单例模式 (Singleton)
- 工厂模式 (Factory)
- 观察者模式 (Observer)
- 装饰器模式 (Decorator)
- 策略模式 (Strategy)

### python/frameworks.md
- Flask 快速开始和进阶用法
- Django 项目结构和常用功能
- FastAPI 高性能API开发
- 框架选择建议

### javascript/patterns.md
- 模块模式 (Module)
- 观察者模式 (Observer)
- 工厂模式 (Factory)
- 单例模式 (Singleton)
- 策略模式 (Strategy)
- 代理模式 (Proxy)

### javascript/frameworks.md
- React 组件和Hooks
- Vue.js 基础和Composition API
- Express.js 路由和中间件
- 框架选择建议

### general/design-patterns.md
- 创建型模式：单例、工厂方法、抽象工厂、建造者
- 结构型模式：适配器、装饰器、代理、外观
- 行为型模式：观察者、策略、命令、迭代器、模板方法

### general/coding-standards.md
- Python 命名规范、代码组织、文档字符串、PEP 8
- JavaScript 命名规范、JSDoc、ES6+ 最佳实践
- 通用编码原则：DRY、KISS、单一职责、早返回
