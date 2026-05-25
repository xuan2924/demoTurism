# 测试与质量保证skill

## 职责

本skill负责软件开发过程中的测试与质量保证工作，包括：

1. **测试用例生成**：根据源代码自动生成测试用例
2. **代码质量分析**：检测代码风格、命名规范和复杂度问题
3. **函数提取**：从代码中解析函数定义和参数信息

## 使用方式

### 生成测试用例
```python
from skills.testing import generate_test_cases

code = """
def add(a, b):
    return a + b
"""
test_cases = generate_test_cases(code)
# 返回包含 test_add 函数的测试用例列表
```

### 分析代码质量
```python
from skills.testing import analyze_code_quality

result = analyze_code_quality(code)
# 返回：{"issues": [...], "score": 90}
# issues 包含 style、naming、complexity 类型的问题
# score 范围 0-100，每个问题扣10分
```

### 提取函数信息
```python
from skills.testing import extract_functions

functions = extract_functions(code)
# 返回：{"func_name": {"params": [...], "line": "..."}}
```

## 知识库内容

### strategies.md
- 测试金字塔（单元测试70%、集成测试20%、端到端测试10%）
- 测试驱动开发（TDD）
- 行为驱动开发（BDD）
- 测试类型（功能、性能、安全、可用性）

### tools.md
- Python测试工具（pytest、unittest）
- JavaScript测试工具（Jest、Mocha）
- 代码质量工具（ESLint、Pylint）

### best-practices.md
- 测试命名规范（test_[功能]_[场景]_[预期结果]）
- 测试结构（Arrange-Act-Assert）
- 测试原则（独立、快速、可重复）
- 常见测试错误
