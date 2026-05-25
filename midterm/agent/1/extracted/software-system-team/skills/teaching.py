# skills/teaching.py
"""
知识教学skill
负责编程知识教学、学习路径规划和概念解释
"""


def get_learning_path(technology, level):
    """
    根据技术和水平生成学习路径

    Args:
        technology: 技术名称（python、javascript等）
        level: 水平（beginner、intermediate、advanced）

    Returns:
        dict: 学习路径
    """
    paths = {
        'python': {
            'beginner': {
                'steps': [
                    {'title': 'Python基础语法', 'duration': '2小时'},
                    {'title': '数据类型和变量', 'duration': '2小时'},
                    {'title': '控制流程', 'duration': '2小时'},
                    {'title': '函数和模块', 'duration': '3小时'},
                    {'title': '面向对象编程', 'duration': '4小时'}
                ],
                'total_duration': '13小时'
            },
            'intermediate': {
                'steps': [
                    {'title': '高级数据结构', 'duration': '3小时'},
                    {'title': '文件操作', 'duration': '2小时'},
                    {'title': '异常处理', 'duration': '2小时'},
                    {'title': '装饰器和生成器', 'duration': '3小时'},
                    {'title': '标准库详解', 'duration': '4小时'}
                ],
                'total_duration': '14小时'
            },
            'advanced': {
                'steps': [
                    {'title': '元编程', 'duration': '4小时'},
                    {'title': '并发编程', 'duration': '4小时'},
                    {'title': '性能优化', 'duration': '3小时'},
                    {'title': '设计模式', 'duration': '4小时'},
                    {'title': '框架开发', 'duration': '5小时'}
                ],
                'total_duration': '20小时'
            }
        },
        'javascript': {
            'beginner': {
                'steps': [
                    {'title': 'JavaScript基础', 'duration': '2小时'},
                    {'title': 'DOM操作', 'duration': '3小时'},
                    {'title': '事件处理', 'duration': '2小时'},
                    {'title': '异步编程', 'duration': '3小时'},
                    {'title': 'ES6+特性', 'duration': '3小时'}
                ],
                'total_duration': '13小时'
            },
            'intermediate': {
                'steps': [
                    {'title': '闭包和作用域', 'duration': '3小时'},
                    {'title': '原型和继承', 'duration': '3小时'},
                    {'title': '模块系统', 'duration': '2小时'},
                    {'title': '错误处理', 'duration': '2小时'},
                    {'title': 'API交互', 'duration': '3小时'}
                ],
                'total_duration': '13小时'
            },
            'advanced': {
                'steps': [
                    {'title': '设计模式', 'duration': '4小时'},
                    {'title': '性能优化', 'duration': '3小时'},
                    {'title': '测试框架', 'duration': '3小时'},
                    {'title': '构建工具', 'duration': '3小时'},
                    {'title': '框架原理', 'duration': '5小时'}
                ],
                'total_duration': '18小时'
            }
        }
    }

    return paths.get(technology, {}).get(level, {'steps': [], 'total_duration': '0小时'})


def explain_concept(concept, language):
    """
    解释编程概念

    Args:
        concept: 概念名称
        language: 编程语言

    Returns:
        dict: 解释和示例
    """
    explanations = {
        '变量': {
            'explanation': '变量是存储数据的容器，可以存储不同类型的值。',
            'examples': {
                'python': '''
# Python变量示例
name = "张三"  # 字符串变量
age = 25       # 整数变量
height = 1.75  # 浮点数变量
is_student = True  # 布尔变量
''',
                'javascript': '''
// JavaScript变量示例
let name = "张三";  // 字符串变量
let age = 25;       // 数字变量
let height = 1.75;  // 数字变量
let isStudent = true;  // 布尔变量
'''
            }
        },
        '函数': {
            'explanation': '函数是一段可重用的代码块，执行特定任务。',
            'examples': {
                'python': '''
# Python函数示例
def greet(name):
    return f"Hello, {name}!"

# 调用函数
message = greet("张三")
print(message)  # 输出: Hello, 张三!
''',
                'javascript': '''
// JavaScript函数示例
function greet(name) {
    return `Hello, ${name}!`;
}

// 调用函数
let message = greet("张三");
console.log(message);  // 输出: Hello, 张三!
'''
            }
        },
        '循环': {
            'explanation': '循环用于重复执行一段代码，直到满足特定条件。',
            'examples': {
                'python': '''
# Python循环示例
# for循环
for i in range(5):
    print(f"第{i+1}次循环")

# while循环
count = 0
while count < 5:
    print(f"计数: {count}")
    count += 1
''',
                'javascript': '''
// JavaScript循环示例
// for循环
for (let i = 0; i < 5; i++) {
    console.log(`第${i+1}次循环`);
}

// while循环
let count = 0;
while (count < 5) {
    console.log(`计数: ${count}`);
    count++;
}
'''
            }
        },
        '列表': {
            'explanation': '列表（数组）是有序的数据集合，可以存储多个值。',
            'examples': {
                'python': '''
# Python列表示例
fruits = ["苹果", "香蕉", "橙子"]

# 访问元素
print(fruits[0])  # 输出: 苹果

# 添加元素
fruits.append("葡萄")

# 遍历列表
for fruit in fruits:
    print(fruit)
''',
                'javascript': '''
// JavaScript数组示例
let fruits = ["苹果", "香蕉", "橙子"];

// 访问元素
console.log(fruits[0]);  // 输出: 苹果

// 添加元素
fruits.push("葡萄");

// 遍历数组
fruits.forEach(fruit => {
    console.log(fruit);
});
'''
            }
        },
        '字典': {
            'explanation': '字典（对象）是键值对的数据结构，用于存储关联数据。',
            'examples': {
                'python': '''
# Python字典示例
person = {
    "name": "张三",
    "age": 25,
    "city": "北京"
}

# 访问值
print(person["name"])  # 输出: 张三

# 添加键值对
person["email"] = "zhangsan@example.com"

# 遍历字典
for key, value in person.items():
    print(f"{key}: {value}")
''',
                'javascript': '''
// JavaScript对象示例
let person = {
    name: "张三",
    age: 25,
    city: "北京"
};

// 访问值
console.log(person.name);  // 输出: 张三

// 添加属性
person.email = "zhangsan@example.com";

// 遍历对象
Object.entries(person).forEach(([key, value]) => {
    console.log(`${key}: ${value}`);
});
'''
            }
        }
    }

    return explanations.get(concept, {
        'explanation': None,
        'examples': {},
        'hint': f'知识库中没有"{concept}"的预定义内容，请使用你自身的编程知识或搜索工具来解释这个概念，并提供{language}代码示例。'
    })


def get_tutorial_content(topic):
    """
    获取教程内容

    Args:
        topic: 教程主题

    Returns:
        dict: 教程内容
    """
    tutorials = {
        'python-basics': {
            'title': 'Python基础教程',
            'description': '从零开始学习Python编程',
            'chapters': [
                '第一章：Python简介和环境搭建',
                '第二章：变量和数据类型',
                '第三章：控制流程',
                '第四章：函数和模块',
                '第五章：面向对象编程'
            ]
        },
        'javascript-basics': {
            'title': 'JavaScript基础教程',
            'description': '从零开始学习JavaScript编程',
            'chapters': [
                '第一章：JavaScript简介和环境搭建',
                '第二章：变量和数据类型',
                '第三章：DOM操作',
                '第四章：事件处理',
                '第五章：异步编程'
            ]
        },
        'web-development': {
            'title': 'Web开发入门',
            'description': '学习Web开发的基础知识',
            'chapters': [
                '第一章：HTML基础',
                '第二章：CSS样式',
                '第三章：JavaScript交互',
                '第四章：前端框架',
                '第五章：后端开发'
            ]
        }
    }

    return tutorials.get(topic, {
        'title': f'{topic}教程',
        'description': f'学习{topic}的相关知识',
        'chapters': []
    })
