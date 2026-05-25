# Python教程

## Python简介

Python是一种高级、解释型、通用的编程语言，由Guido van Rossum于1991年创建。Python以其简洁优雅的语法和强大的功能而闻名，广泛应用于Web开发、数据科学、人工智能、自动化等领域。

### Python特点

- **简洁优雅**：语法简洁，易于阅读和学习
- **跨平台**：支持Windows、Mac、Linux等操作系统
- **丰富的库**：拥有庞大的标准库和第三方库
- **动态类型**：变量不需要声明类型
- **面向对象**：支持面向对象编程

## 环境搭建

### 1. 下载Python

访问Python官方网站 https://www.python.org/downloads/ 下载最新版本。

### 2. 验证安装

```bash
# 检查Python版本
python --version

# 检查pip版本
pip --version
```

### 3. 使用pip管理包

```bash
# 安装包
pip install package_name

# 查看已安装的包
pip list

# 升级包
pip install --upgrade package_name

# 卸载包
pip uninstall package_name
```

## 基础语法

### 变量和数据类型

```python
# 变量赋值
name = "张三"        # 字符串
age = 25             # 整数
height = 1.75        # 浮点数
is_student = True    # 布尔值

# 多重赋值
x, y, z = 1, 2, 3

# 类型检查
print(type(name))    # <class 'str'>
print(type(age))     # <class 'int'>
```

### 控制流程

#### 条件语句

```python
score = 85

if score >= 90:
    print("优秀")
elif score >= 80:
    print("良好")
elif score >= 60:
    print("及格")
else:
    print("不及格")
```

#### 循环语句

```python
# for循环
for i in range(5):
    print(i)

# while循环
count = 0
while count < 5:
    print(count)
    count += 1

# break和continue
for i in range(10):
    if i == 3:
        continue  # 跳过本次循环
    if i == 7:
        break     # 终止循环
    print(i)
```

### 函数

```python
# 定义函数
def greet(name):
    """问候函数"""
    return f"Hello, {name}!"

# 带默认参数的函数
def power(base, exponent=2):
    """计算幂"""
    return base ** exponent

# 可变参数
def sum_all(*args):
    """求和函数"""
    return sum(args)

# 关键字参数
def print_info(**kwargs):
    """打印信息"""
    for key, value in kwargs.items():
        print(f"{key}: {value}")

# 调用函数
print(greet("张三"))
print(power(3))        # 输出: 9
print(power(3, 3))     # 输出: 27
print(sum_all(1, 2, 3, 4, 5))  # 输出: 15
print_info(name="张三", age=25)
```

## 面向对象编程

### 类和对象

```python
class Dog:
    """狗类"""

    # 类属性
    species = "犬科"

    def __init__(self, name, age):
        """初始化方法"""
        self.name = name
        self.age = age

    def bark(self):
        """吠叫方法"""
        return f"{self.name}在叫：汪汪！"

    def info(self):
        """信息方法"""
        return f"名字：{self.name}，年龄：{self.age}岁"


# 创建对象
dog1 = Dog("旺财", 3)
dog2 = Dog("小白", 2)

# 调用方法
print(dog1.bark())    # 输出: 旺财在叫：汪汪！
print(dog2.info())    # 输出: 名字：小白，年龄：2岁
print(Dog.species)    # 输出: 犬科
```

### 继承

```python
class Animal:
    """动物基类"""

    def __init__(self, name):
        self.name = name

    def speak(self):
        raise NotImplementedError("子类必须实现此方法")


class Cat(Animal):
    """猫类"""

    def speak(self):
        return f"{self.name}说：喵喵！"


class Dog(Animal):
    """狗类"""

    def speak(self):
        return f"{self.name}说：汪汪！"


# 使用继承
cat = Cat("小猫")
dog = Dog("小狗")
print(cat.speak())  # 输出: 小猫说：喵喵！
print(dog.speak())  # 输出: 小狗说：汪汪！
```

## 文件操作

### 读取文件

```python
# 读取整个文件
with open('file.txt', 'r', encoding='utf-8') as f:
    content = f.read()
    print(content)

# 逐行读取
with open('file.txt', 'r', encoding='utf-8') as f:
    for line in f:
        print(line.strip())
```

### 写入文件

```python
# 写入文件
with open('output.txt', 'w', encoding='utf-8') as f:
    f.write("Hello, World!\n")
    f.write("Python文件操作\n")

# 追加写入
with open('output.txt', 'a', encoding='utf-8') as f:
    f.write("追加的内容\n")
```

## 异常处理

```python
try:
    # 可能出错的代码
    result = 10 / 0
except ZeroDivisionError:
    # 处理特定异常
    print("除数不能为零")
except Exception as e:
    # 处理其他异常
    print(f"发生错误: {e}")
else:
    # 没有异常时执行
    print("执行成功")
finally:
    # 无论是否异常都执行
    print("执行完毕")
```

### 自定义异常

```python
class CustomError(Exception):
    """自定义异常"""
    pass

def validate_age(age):
    if age < 0:
        raise CustomError("年龄不能为负数")
    return True

try:
    validate_age(-1)
except CustomError as e:
    print(f"错误: {e}")
```

## 练习题

1. 创建一个学生成绩管理系统
2. 实现一个简单的文件复制工具
3. 创建一个自定义异常处理系统
4. 实现一个简单的装饰器
