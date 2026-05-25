# 需求分析与设计skill

## 职责

本skill负责软件开发过程中的需求分析与设计工作，包括：

1. **需求提取**：从项目描述中提取功能需求和非功能需求
2. **需求分析**：分析需求的完整性、一致性和可行性
3. **文档生成**：根据需求生成设计文档

## 使用方式

### 分析项目需求
```python
from skills.requirements import analyze_requirements

result = analyze_requirements("用户管理系统")
# 返回：{"functional_requirements": [...], "non_functional_requirements": [...]}
```

### 提取功能需求
```python
from skills.requirements import extract_functional_requirements

requirements = extract_functional_requirements("用户可以注册、登录、修改个人信息")
```

### 提取非功能需求
```python
from skills.requirements import extract_non_functional_requirements

requirements = extract_non_functional_requirements("系统需要高性能、安全可靠")
```

### 生成设计文档
```python
from skills.requirements import generate_design_document

doc = generate_design_document(requirements)
# 返回Markdown格式的设计文档
```

## 知识库内容

### best-practices.md
- 需求收集方法（用户访谈、问卷调查、原型验证、竞品分析）
- 文档规范（需求文档结构、编写原则）
- 常见错误（需求不明确、过度设计、忽略非功能需求等）
- 验证方法（需求评审、原型验证、需求追踪）

### methodologies.md
- 用户故事（定义、示例、INVEST原则）
- 用例分析（用例图元素、用例描述模板）
- 优先级排序（MoSCoW方法、价值-复杂度矩阵、Kano模型）
- 变更管理（变更流程、变更影响分析、变更控制委员会）
