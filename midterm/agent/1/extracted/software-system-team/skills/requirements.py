# skills/requirements.py
"""
需求分析与设计skill
负责分析软件需求，生成功能需求和非功能需求，以及设计文档
"""


def analyze_requirements(project_description):
    """
    分析项目描述，提取功能需求和非功能需求

    Args:
        project_description: 项目描述文本

    Returns:
        dict: 包含 functional_requirements 和 non_functional_requirements 的字典
    """
    functional = extract_functional_requirements(project_description)
    non_functional = extract_non_functional_requirements(project_description)

    return {
        "functional_requirements": functional,
        "non_functional_requirements": non_functional
    }


def extract_functional_requirements(description):
    """
    从描述中提取功能需求
    基于关键词匹配识别功能相关的需求

    Args:
        description: 需求描述文本

    Returns:
        list: 功能需求列表
    """
    functional_keywords = [
        "用户", "注册", "登录", "管理", "查询", "添加", "删除", "修改",
        "创建", "编辑", "搜索", "浏览", "查看", "操作", "处理", "订单",
        "支付", "商品", "内容", "权限", "角色", "通知", "消息", "报表",
        "统计", "导入", "导出", "上传", "下载",
        "数据库", "MySQL", "存储", "持久化", "关联", "外键", "索引"
    ]

    requirements = []
    desc_lower = description.lower()

    for keyword in functional_keywords:
        if keyword in desc_lower:
            requirements.append(f"支持{keyword}相关功能")

    # 如果没有匹配到关键词，返回默认功能需求
    if not requirements:
        requirements = [
            "用户管理功能",
            "数据处理功能",
            "信息展示功能"
        ]

    return requirements


def extract_non_functional_requirements(description):
    """
    从描述中提取非功能需求
    基于关键词匹配识别性能、安全等非功能需求
    安全性和可扩展性始终包含；高性能仅在相关时添加

    Args:
        description: 需求描述文本

    Returns:
        list: 非功能需求列表
    """
    # 始终包含安全性和可扩展性
    requirements = [
        "系统应具备完善的安全机制",
        "系统应支持水平扩展"
    ]

    desc_lower = description.lower()

    # 高性能仅在描述中包含性能相关关键词时添加
    if "性能" in desc_lower or "高效" in desc_lower or "并发" in desc_lower:
        requirements.append("系统响应时间应小于2秒")

    # 其他可选非功能需求
    optional_mapping = {
        "可靠": "系统应保证99.9%的可用性",
        "稳定": "系统应保证稳定运行",
        "容错": "系统应具备容错和恢复能力",
        "可维护": "系统应易于维护和升级",
        "兼容": "系统应兼容主流浏览器和设备"
    }

    for keyword, requirement in optional_mapping.items():
        if keyword in desc_lower:
            requirements.append(requirement)

    return requirements


def generate_design_document(requirements):
    """
    根据需求生成设计文档

    Args:
        requirements: 包含 functional_requirements 和 non_functional_requirements 的字典

    Returns:
        str: Markdown格式的设计文档
    """
    doc = "# 软件设计文档\n\n"

    # 功能需求部分
    doc += "## 功能需求\n\n"
    for i, req in enumerate(requirements.get("functional_requirements", []), 1):
        doc += f"{i}. {req}\n"
    doc += "\n"

    # 非功能需求部分
    doc += "## 非功能需求\n\n"
    for i, req in enumerate(requirements.get("non_functional_requirements", []), 1):
        doc += f"{i}. {req}\n"
    doc += "\n"

    # 架构设计部分
    doc += "## 架构设计\n\n"
    doc += "待设计\n\n"

    # 数据库设计部分
    doc += "## 数据库设计\n\n"
    doc += "待设计\n\n"

    # 接口设计部分
    doc += "## 接口设计\n\n"
    doc += "待设计\n"

    return doc
