# JavaScript教程

## JavaScript简介

JavaScript是一种高级、解释型、动态的编程语言，最初用于网页交互，现在广泛应用于前端、后端、移动应用等领域。

### JavaScript特点

- **动态类型**：变量类型在运行时确定
- **基于原型**：使用原型继承而非类继承
- **事件驱动**：支持事件处理和回调函数
- **跨平台**：可在浏览器和Node.js中运行
- **函数式编程**：支持高阶函数和闭包

## 环境搭建

### 1. 安装Node.js

访问Node.js官方网站 https://nodejs.org/ 下载LTS版本。

### 2. 验证安装

```bash
# 检查Node.js版本
node --version

# 检查npm版本
npm --version
```

### 3. 使用npm管理包

```bash
# 初始化项目
npm init

# 安装包
npm install package_name

# 安装开发依赖
npm install --save-dev package_name

# 运行脚本
npm run script_name
```

## 基础语法

### 变量和数据类型

```javascript
// 变量声明
let name = "张三";        // 字符串
let age = 25;             // 数字
let height = 1.75;        // 数字
let isStudent = true;     // 布尔值

// 常量
const PI = 3.14159;

// 模板字符串
let message = `姓名: ${name}, 年龄: ${age}`;

// 类型检查
console.log(typeof name);   // "string"
console.log(typeof age);    // "number"
console.log(typeof isStudent); // "boolean"
```

### 控制流程

#### 条件语句

```javascript
let score = 85;

if (score >= 90) {
    console.log("优秀");
} else if (score >= 80) {
    console.log("良好");
} else if (score >= 60) {
    console.log("及格");
} else {
    console.log("不及格");
}

// 三元运算符
let result = score >= 60 ? "及格" : "不及格";
```

#### 循环语句

```javascript
// for循环
for (let i = 0; i < 5; i++) {
    console.log(i);
}

// while循环
let count = 0;
while (count < 5) {
    console.log(count);
    count++;
}

// for...of循环（数组）
let fruits = ["苹果", "香蕉", "橙子"];
for (let fruit of fruits) {
    console.log(fruit);
}

// for...in循环（对象）
let person = {name: "张三", age: 25};
for (let key in person) {
    console.log(`${key}: ${person[key]}`);
}
```

### 函数

```javascript
// 函数声明
function greet(name) {
    return `Hello, ${name}!`;
}

// 函数表达式
const add = function(a, b) {
    return a + b;
};

// 箭头函数
const multiply = (a, b) => a * b;

// 带默认参数的函数
function power(base, exponent = 2) {
    return Math.pow(base, exponent);
}

// 剩余参数
function sum(...numbers) {
    return numbers.reduce((total, num) => total + num, 0);
}

// 调用函数
console.log(greet("张三"));
console.log(add(1, 2));
console.log(multiply(3, 4));
console.log(power(3));      // 输出: 9
console.log(power(3, 3));   // 输出: 27
console.log(sum(1, 2, 3, 4, 5));  // 输出: 15
```

## DOM操作

### 获取元素

```javascript
// 通过ID获取
let element = document.getElementById("myId");

// 通过类名获取
let elements = document.getElementsByClassName("myClass");

// 通过标签名获取
let paragraphs = document.getElementsByTagName("p");

// 通过CSS选择器获取
let element = document.querySelector(".myClass");
let elements = document.querySelectorAll(".myClass");
```

### 修改内容

```javascript
// 修改文本内容
element.textContent = "新文本";

// 修改HTML内容
element.innerHTML = "<strong>加粗文本</strong>";

// 修改属性
element.setAttribute("class", "newClass");
element.id = "newId";

// 修改样式
element.style.color = "red";
element.style.fontSize = "20px";
```

### 添加事件

```javascript
// 添加点击事件
element.addEventListener("click", function() {
    console.log("元素被点击了");
});

// 箭头函数写法
element.addEventListener("click", () => {
    console.log("元素被点击了");
});

// 常用事件类型
// click, dblclick, mouseenter, mouseleave
// keydown, keyup, keypress
// submit, change, input, focus, blur
// load, resize, scroll
```

## 异步编程

### Promise

```javascript
// 创建Promise
function fetchData() {
    return new Promise((resolve, reject) => {
        setTimeout(() => {
            let data = {name: "张三", age: 25};
            resolve(data);
            // reject(new Error("获取数据失败"));
        }, 1000);
    });
}

// 使用Promise
fetchData()
    .then(data => {
        console.log("获取数据成功:", data);
    })
    .catch(error => {
        console.error("获取数据失败:", error);
    });
```

### Async/Await

```javascript
// async函数
async function getData() {
    try {
        let data = await fetchData();
        console.log("获取数据成功:", data);
    } catch (error) {
        console.error("获取数据失败:", error);
    }
}

// 调用async函数
getData();
```

### Fetch API

```javascript
// GET请求
fetch("https://api.example.com/data")
    .then(response => response.json())
    .then(data => console.log(data))
    .catch(error => console.error("错误:", error));

// POST请求
fetch("https://api.example.com/data", {
    method: "POST",
    headers: {
        "Content-Type": "application/json"
    },
    body: JSON.stringify({name: "张三", age: 25})
})
    .then(response => response.json())
    .then(data => console.log(data))
    .catch(error => console.error("错误:", error));

// 使用async/await
async function postData() {
    try {
        let response = await fetch("https://api.example.com/data", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({name: "张三", age: 25})
        });
        let data = await response.json();
        console.log(data);
    } catch (error) {
        console.error("错误:", error);
    }
}
```

## 练习题

1. 创建一个待办事项列表应用
2. 实现一个简单的图片轮播器
3. 使用Fetch API获取天气数据
4. 创建一个表单验证系统
