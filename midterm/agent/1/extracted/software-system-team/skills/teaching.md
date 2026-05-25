# 知识教学模块（核心模块）

## 模块名称

知识教学模块（Teaching Skill）

## 职责

- 提供系统化的编程知识教学
- 根据学习者水平生成个性化学习路径
- 解释编程概念并提供代码示例
- 管理和维护知识库内容
- 支持多种编程语言和框架的教学

## 使用方式

### 生成学习路径

```python
from skills.teaching import get_learning_path

# 获取Python初学者学习路径
path = get_learning_path("python", "beginner")
print(path)

# 输出示例:
# {
#     'steps': [
#         {'title': 'Python基础语法', 'duration': '2小时'},
#         {'title': '数据类型和变量', 'duration': '2小时'},
#         {'title': '控制流程', 'duration': '2小时'},
#         {'title': '函数和模块', 'duration': '3小时'},
#         {'title': '面向对象编程', 'duration': '4小时'}
#     ],
#     'total_duration': '13小时'
# }
```

### 解释编程概念

```python
from skills.teaching import explain_concept

# 解释变量概念
explanation = explain_concept("变量", "python")
print(explanation)

# 输出示例:
# {
#     'explanation': '变量是存储数据的容器，可以存储不同类型的值。',
#     'examples': {
#         'python': '''
# # Python变量示例
# name = "张三"  # 字符串变量
# age = 25       # 整数变量
# height = 1.75  # 浮点数变量
# is_student = True  # 布尔变量
# '''
#     }
# }
```

### 获取教程内容

```python
from skills.teaching import get_tutorial_content

# 获取Python基础教程
tutorial = get_tutorial_content('python-basics')
print(tutorial)

# 输出示例:
# {
#     'title': 'Python基础教程',
#     'description': '从零开始学习Python编程',
#     'chapters': [
#         '第一章：Python简介和环境搭建',
#         '第二章：变量和数据类型',
#         '第三章：控制流程',
#         '第四章：函数和模块',
#         '第五章：面向对象编程'
#     ]
# }
```

## 知识库说明

本模块的知识库存储在 `knowledge-base/teaching/` 目录下，包含以下子目录：

### fundamentals/ - 编程基础

- `programming-basics.md` - 编程基础概念、变量、数据类型、控制流程
- `data-structures.md` - 常用数据结构：数组、栈、队列、链表、树
- `algorithms.md` - 基础算法：排序、搜索、递归

### languages/ - 编程语言教程

- `python-tutorial.md` - Python语言完整教程
- `javascript-tutorial.md` - JavaScript语言完整教程

### frameworks/ - 框架教程

- `django-tutorial.md` - Django Web框架教程
- `flask-tutorial.md` - Flask Web框架教程
- `react-tutorial.md` - React前端框架教程
- `vue-tutorial.md` - Vue.js前端框架教程

### best-practices/ - 最佳实践

- `coding-standards.md` - 编码规范和命名约定
- `design-patterns-tutorial.md` - 设计模式教程
- `testing-tutorial.md` - 测试教程和最佳实践

## 教学特色

### 1. 渐进式学习

学习路径按照由浅入深的顺序组织，从基础概念开始，逐步深入到高级主题。每个学习步骤都有明确的时间预估，帮助学习者合理规划学习时间。

### 2. 代码示例

每个知识点都配有详细的代码示例，支持Python和JavaScript两种语言。代码示例可以直接运行，帮助学习者通过实践理解概念。

### 3. 实践项目

知识库中包含大量实践项目和练习题，鼓励学习者通过动手实践巩固所学知识。项目涵盖Web开发、数据处理、算法实现等多个领域。

### 4. 个性化学习

根据学习者的技术水平（初学者、中级、高级）提供不同的学习内容和路径。学习者可以根据自己的需求选择合适的学习内容。

### 5. 进度跟踪

系统记录学习者的学习进度，帮助学习者了解自己的学习情况。可以生成学习报告，展示已学内容和待学内容。

## 支持的技术栈

### 编程语言

- Python
- JavaScript

### Web框架

- Django（Python）
- Flask（Python）
- React（JavaScript）
- Vue.js（JavaScript）

### 知识领域

- 编程基础
- 数据结构与算法
- 面向对象编程
- Web开发
- 测试与质量保证
- 设计模式
- 编码规范

## 扩展知识库

要添加新的教学内容，只需在相应的目录下创建新的Markdown文件，并更新`get_tutorial_content`函数即可。知识库采用模块化设计，便于维护和扩展。
