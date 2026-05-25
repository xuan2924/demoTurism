# skills/testing.py
"""
测试与质量保证skill
负责生成测试用例、分析代码质量
"""


def generate_test_cases(code):
    """
    根据代码生成测试用例

    Args:
        code: 源代码

    Returns:
        list: 测试用例列表
    """
    test_cases = []

    # 分析函数定义
    functions = extract_functions(code)

    for func_name, func_info in functions.items():
        # 为每个函数生成基本测试用例
        test_case = f"""
def test_{func_name}():
    # 测试{func_name}函数的基本功能
    result = {func_name}({', '.join(['test_input'] * len(func_info['params']))})
    assert result is not None
"""
        test_cases.append(test_case)

    return test_cases


def extract_functions(code):
    """从代码中提取函数信息"""
    functions = {}
    lines = code.split('\n')

    for line in lines:
        if line.strip().startswith('def '):
            # 解析函数定义
            func_def = line.strip()
            func_name = func_def.split('(')[0].replace('def ', '')
            params = func_def.split('(')[1].split(')')[0].split(',')
            params = [p.strip() for p in params if p.strip()]

            functions[func_name] = {
                'params': params,
                'line': func_def
            }

    return functions


def analyze_code_quality(code):
    """
    分析代码质量

    Args:
        code: 源代码

    Returns:
        dict: 质量分析结果
    """
    issues = []

    # 检查代码风格问题
    lines = code.split('\n')
    for i, line in enumerate(lines, 1):
        # 检查行长度
        if len(line) > 100:
            issues.append({
                'line': i,
                'type': 'style',
                'message': f'行长度超过100字符 ({len(line)}字符)'
            })

        # 检查命名规范
        if '=' in line and not line.strip().startswith('#'):
            var_name = line.split('=')[0].strip()
            if var_name and not var_name.islower() and '_' not in var_name:
                issues.append({
                    'line': i,
                    'type': 'naming',
                    'message': f'变量 {var_name} 应该使用snake_case命名'
                })

    # 检查代码复杂度
    if code.count('if ') > 5:
        issues.append({
            'line': 0,
            'type': 'complexity',
            'message': '条件语句过多，考虑重构'
        })

    return {
        'issues': issues,
        'score': max(0, 100 - len(issues) * 10)
    }
