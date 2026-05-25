# 编程基础

## 什么是编程

编程（Programming）是编写计算机程序的过程，通过特定的编程语言向计算机发出指令，让计算机执行特定的任务。编程的核心是解决问题 - 将现实世界的问题转化为计算机可以理解和执行的步骤。

## 编程语言分类

### 低级语言

低级语言更接近计算机硬件，执行效率高但可读性差：

- **机器语言**：二进制代码（0和1），计算机直接执行
- **汇编语言**：使用助记符（如MOV、ADD），需要汇编器转换

### 高级语言

高级语言更接近人类语言，易于学习和使用：

- **编译型语言**：C、C++、Go、Rust - 需要编译器转换为机器码
- **解释型语言**：Python、JavaScript、Ruby - 逐行解释执行
- **混合型语言**：Java、C# - 编译为字节码，由虚拟机执行

## 程序的基本结构

### 1. 顺序结构

代码按照从上到下的顺序依次执行：

```python
# 顺序结构示例
name = "张三"
age = 25
print(f"姓名: {name}")
print(f"年龄: {age}")
```

### 2. 选择结构

根据条件选择执行不同的代码：

```python
# 选择结构示例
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

### 3. 循环结构

重复执行某段代码：

```python
# for循环示例
for i in range(5):
    print(f"第{i+1}次循环")

# while循环示例
count = 0
while count < 5:
    print(f"计数: {count}")
    count += 1
```

## 变量和数据类型

### 变量

变量是存储数据的容器，通过变量名访问存储的值：

```python
# 变量赋值
name = "张三"        # 字符串
age = 25             # 整数
height = 1.75        # 浮点数
is_student = True    # 布尔值
```

### 基本数据类型

#### 1. 整数（int）

```python
# 整数类型
x = 10
y = -5
z = 0
print(type(x))  # <class 'int'>
```

#### 2. 浮点数（float）

```python
# 浮点数类型
pi = 3.14159
price = 99.99
print(type(pi))  # <class 'float'>
```

#### 3. 字符串（str）

```python
# 字符串类型
name = "张三"
message = 'Hello, World!'
multi_line = """这是一个
多行字符串"""

# 字符串操作
print(len(name))          # 长度
print(name.upper())       # 转大写
print(message.replace("World", "Python"))  # 替换
```

#### 4. 布尔值（bool）

```python
# 布尔类型
is_true = True
is_false = False

# 布尔运算
print(True and False)   # False
print(True or False)    # True
print(not True)         # False
```

#### 5. 列表（list）

```python
# 列表类型
fruits = ["苹果", "香蕉", "橙子"]

# 列表操作
fruits.append("葡萄")    # 添加元素
fruits.remove("香蕉")    # 删除元素
print(fruits[0])         # 访问元素
print(len(fruits))       # 列表长度
```

#### 6. 字典（dict）

```python
# 字典类型
person = {
    "name": "张三",
    "age": 25,
    "city": "北京"
}

# 字典操作
print(person["name"])           # 访问值
person["email"] = "zs@mail.com" # 添加键值对
print(person.get("phone", "无")) # 获取值，带默认值
```

## 输入输出

### 输出（print）

```python
# 基本输出
print("Hello, World!")

# 格式化输出
name = "张三"
age = 25
print(f"姓名: {name}, 年龄: {age}")

# 多个值输出
print("姓名:", name, "年龄:", age)
```

### 输入（input）

```python
# 获取用户输入
name = input("请输入您的姓名: ")
age = int(input("请输入您的年龄: "))

print(f"您好, {name}! 您今年{age}岁。")
```

## 练习题

1. 创建一个程序，计算两个数的和、差、积、商
2. 编写一个程序，判断一个数是奇数还是偶数
3. 使用循环打印九九乘法表
4. 创建一个简单的计算器程序
