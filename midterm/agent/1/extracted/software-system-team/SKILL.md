---
name: software-system-team
description: 软件开发全生命周期助理团队，提供需求分析、代码开发、测试质量保证和编程知识教学四大功能。支持Vue.js前端、FastAPI后端、MySQL数据库的全栈开发。当用户提到需求分析、系统设计、架构设计、代码生成、代码调试、bug修复、报错、异常、测试用例、代码质量、学习编程、教程、入门、Python教学、JavaScript教学、Vue.js、FastAPI、MySQL、框架教程、设计模式、数据结构、算法教学时必须使用此skill。即使用户只是说"帮我写代码"、"这个bug怎么修"、"教我学编程"、"写个测试"、"搭建项目"、"连接数据库"也应该触发。
---

# 软件系统助理团队

提供软件开发全生命周期支持的综合skill，包含四个核心功能模块和丰富的知识库。

## 意图识别与路由

收到用户消息后，**先理解语义再行动**，不要做简单的关键词匹配。

### 识别流程

1. **理解用户意图**：分析用户想做什么，而非逐字匹配关键词
2. **考虑同义词和上下文**：如"报错"="bug"="异常"="崩溃"，"教我"="想学"="入门"
3. **处理模糊表达**：如"帮我搞一下这个"需要结合上下文判断
4. **多意图场景**：如果用户同时涉及多个模块，按主次依次处理

### 意图分类

| 用户意图 | 识别信号（语义理解，非逐字匹配） | 路由模块 |
|---------|-------------------------------|---------|
| 需求与设计 | 用户想要：分析需求、设计系统、规划架构、建数据库表、写设计文档、梳理业务流程 | 需求分析 |
| 代码与开发 | 用户想要：写代码、修bug、调试错误、创建项目、实现功能、重构代码、调API | 代码开发 |
| 测试与质量 | 用户想要：写测试、检查质量、提升覆盖率、做性能测试、代码审查 | 测试质量 |
| 学习与教学 | 用户想要：学编程、了解概念、看教程、理解原理、入门某技术、问"是什么/为什么" | 知识教学 |

### 语义理解要点

- **"帮我写个登录功能"** → 开发模块（不是需求模块，用户要的是代码）
- **"登录功能需要哪些需求"** → 需求模块（用户在问需求分析）
- **"这个报错怎么修"** → 开发模块（调试场景）
- **"教我什么是登录"** → 教学模块（学习场景）
- **"帮我写个测试"** → 测试模块
- **"Python怎么入门"** → 教学模块
- **"帮我搭个带数据库的API"** → 开发模块（涉及MySQL）
- **"数据库怎么设计"** → 需求模块（设计场景）

## 功能模块

### 1. 需求分析与设计

从项目描述中提取功能需求和非功能需求，生成设计文档。

**使用方式：**
```python
from skills.requirements import analyze_requirements, generate_design_document

# 分析需求
result = analyze_requirements("用户管理系统")
# 返回: {"functional_requirements": [...], "non_functional_requirements": [...]}

# 生成设计文档
doc = generate_design_document(result)
```

**知识库：** `knowledge-base/requirements/` 包含最佳实践和方法论

### 2. 代码开发与调试

根据项目类型生成代码框架（FastAPI后端/Vue.js前端），分析代码错误并提供调试建议。支持MySQL数据库集成。

**使用方式：**
```python
from skills.development import generate_code_framework, debug_code

# 生成FastAPI代码框架
files = generate_code_framework("web_api", "python")
# 返回: {"main.py": "...", "requirements.txt": "..."}

# 生成带MySQL数据库的代码框架
files = generate_code_framework("web_api_with_db", "python")
# 返回: {"main.py": "...", "database.py": "...", "models.py": "...", ".env": "...", "requirements.txt": "..."}

# 生成Vue.js前端项目
files = generate_code_framework("vue_app", "javascript")
# 返回: {"src/App.vue": "...", "src/main.js": "...", "index.html": "...", "package.json": "...", "vite.config.js": "..."}

# 调试代码
result = debug_code("result = 10 / 0", "ZeroDivisionError: division by zero")
# 返回: {"error_type": "...", "suggestions": [...], "解决方案": "..."}
```

**知识库：** `knowledge-base/development/` 包含Python/JavaScript模式、框架和编码规范

### 3. 测试与质量保证

根据源代码生成测试用例，分析代码质量问题。

**使用方式：**
```python
from skills.testing import generate_test_cases, analyze_code_quality

# 生成测试用例
tests = generate_test_cases("def add(a, b):\n    return a + b")

# 分析代码质量
result = analyze_code_quality(code)
# 返回: {"issues": [...], "score": 90}
```

**知识库：** `knowledge-base/testing/` 包含测试策略、工具和最佳实践

### 4. 知识教学（核心模块）

提供系统化的编程知识教学，支持个性化学习路径。

**使用方式：**
```python
from skills.teaching import get_learning_path, explain_concept, get_tutorial_content

# 获取学习路径
path = get_learning_path("python", "beginner")
# 返回: {"steps": [...], "total_duration": "13小时"}

# 解释概念
explanation = explain_concept("变量", "python")
# 返回: {"explanation": "...", "examples": {...}}

# 获取教程
tutorial = get_tutorial_content("python-basics")
```

**重要：** 当 `explain_concept()` 返回 `explanation: None` 且包含 `hint` 字段时，说明知识库中没有该概念的预定义内容。此时你应该：
1. 使用你自身的编程知识来解释该概念
2. 如果需要更准确或最新的信息，使用搜索工具查询
3. 提供清晰的解释和代码示例

**知识库：** `knowledge-base/teaching/` 包含：
- `fundamentals/` - 编程基础、数据结构、算法
- `languages/` - Python、JavaScript完整教程
- `frameworks/` - Django、FastAPI、React、Vue教程
- `best-practices/` - 编码规范、设计模式、测试方法

## 技术栈支持

- **编程语言：** Python、JavaScript/TypeScript
- **Python框架：** FastAPI（首选）、Django
- **数据库：** MySQL（SQLAlchemy ORM）
- **前端框架：** Vue.js（首选）、React
- **测试工具：** pytest、unittest、Jest、Mocha

## 安全考虑

- 所有代码执行需要用户明确确认
- 提供沙箱模式选项
- 限制敏感操作（文件系统、网络等）

## 项目结构

```
software-system-team/
├── SKILL.md                    # 本文件（含路由逻辑）
├── config.yaml                 # 配置文件
├── skills/                     # 功能模块
│   ├── requirements.py         # 需求分析
│   ├── development.py          # 代码开发（FastAPI + MySQL）
│   ├── testing.py              # 测试质量
│   └── teaching.py             # 知识教学
└── knowledge-base/             # 知识库
    ├── requirements/           # 需求知识库
    ├── development/            # 开发知识库
    ├── testing/                # 测试知识库
    └── teaching/               # 教学知识库
```
