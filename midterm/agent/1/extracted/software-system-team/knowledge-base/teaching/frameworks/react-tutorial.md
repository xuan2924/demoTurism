# React教程

## React简介

React是一个用于构建用户界面的JavaScript库，由Facebook开发。它采用组件化开发模式，使用虚拟DOM提高性能。

### React特点

- **组件化**：UI拆分为独立可复用的组件
- **虚拟DOM**：提高渲染性能
- **单向数据流**：数据流向清晰
- **JSX语法**：JavaScript和HTML混合语法
- **丰富的生态系统**：大量的第三方库和工具

## 安装和配置

### 1. 创建React项目

```bash
# 使用Create React App
npx create-react-app my-app

# 进入项目目录
cd my-app

# 启动开发服务器
npm start
```

### 2. 项目结构

```
my-app/
├── node_modules/
├── public/
│   ├── index.html
│   └── favicon.ico
├── src/
│   ├── App.js
│   ├── App.css
│   ├── index.js
│   └── index.css
├── package.json
└── README.md
```

## 组件基础

### 函数组件

```jsx
// src/components/Greeting.js
import React from 'react';

function Greeting({ name }) {
    return (
        <div>
            <h1>Hello, {name}!</h1>
            <p>欢迎学习React</p>
        </div>
    );
}

export default Greeting;
```

### 类组件

```jsx
// src/components/Counter.js
import React, { Component } from 'react';

class Counter extends Component {
    constructor(props) {
        super(props);
        this.state = {
            count: 0
        };
    }

    increment = () => {
        this.setState({ count: this.state.count + 1 });
    };

    render() {
        return (
            <div>
                <p>计数: {this.state.count}</p>
                <button onClick={this.increment}>增加</button>
            </div>
        );
    }
}

export default Counter;
```

## 状态和生命周期

### useState Hook

```jsx
import React, { useState } from 'react';

function Counter() {
    const [count, setCount] = useState(0);

    return (
        <div>
            <p>计数: {count}</p>
            <button onClick={() => setCount(count + 1)}>增加</button>
            <button onClick={() => setCount(count - 1)}>减少</button>
        </div>
    );
}

export default Counter;
```

### useEffect Hook

```jsx
import React, { useState, useEffect } from 'react';

function Timer() {
    const [seconds, setSeconds] = useState(0);

    useEffect(() => {
        const interval = setInterval(() => {
            setSeconds(seconds => seconds + 1);
        }, 1000);

        // 清理函数
        return () => clearInterval(interval);
    }, []);  // 空依赖数组表示只在挂载时执行

    return (
        <div>
            <p>已运行: {seconds}秒</p>
        </div>
    );
}

export default Timer;
```

### 数据获取

```jsx
import React, { useState, useEffect } from 'react';

function UserProfile({ userId }) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetch(`https://api.example.com/users/${userId}`)
            .then(response => response.json())
            .then(data => {
                setUser(data);
                setLoading(false);
            })
            .catch(error => {
                console.error('获取用户失败:', error);
                setLoading(false);
            });
    }, [userId]);

    if (loading) return <div>加载中...</div>;
    if (!user) return <div>用户不存在</div>;

    return (
        <div>
            <h2>{user.name}</h2>
            <p>邮箱: {user.email}</p>
        </div>
    );
}

export default UserProfile;
```

## 事件处理

### 基本事件处理

```jsx
function Button() {
    const handleClick = (e) => {
        e.preventDefault();
        console.log('按钮被点击了');
    };

    return (
        <button onClick={handleClick}>
            点击我
        </button>
    );
}
```

### 带参数的事件处理

```jsx
function ItemList() {
    const items = ['苹果', '香蕉', '橙子'];

    const handleItemClick = (item) => {
        console.log(`点击了: ${item}`);
    };

    return (
        <ul>
            {items.map((item, index) => (
                <li key={index} onClick={() => handleItemClick(item)}>
                    {item}
                </li>
            ))}
        </ul>
    );
}
```

### 表单处理

```jsx
function LoginForm() {
    const [formData, setFormData] = useState({
        username: '',
        password: ''
    });

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: value
        }));
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        console.log('表单数据:', formData);
    };

    return (
        <form onSubmit={handleSubmit}>
            <div>
                <label>用户名:</label>
                <input
                    type="text"
                    name="username"
                    value={formData.username}
                    onChange={handleChange}
                />
            </div>
            <div>
                <label>密码:</label>
                <input
                    type="password"
                    name="password"
                    value={formData.password}
                    onChange={handleChange}
                />
            </div>
            <button type="submit">登录</button>
        </form>
    );
}
```

## 条件渲染

```jsx
function Greeting({ isLoggedIn }) {
    if (isLoggedIn) {
        return <h1>欢迎回来!</h1>;
    }
    return <h1>请先登录</h1>;
}

// 或者使用三元运算符
function Greeting2({ isLoggedIn }) {
    return (
        <div>
            {isLoggedIn ? <h1>欢迎回来!</h1> : <h1>请先登录</h1>}
        </div>
    );
}
```

## 列表渲染

```jsx
function TodoList() {
    const todos = ['学习React', '做练习', '写项目'];

    return (
        <ul>
            {todos.map((todo, index) => (
                <li key={index}>{todo}</li>
            ))}
        </ul>
    );
}
```

## 练习题

1. 创建一个待办事项应用
2. 实现一个天气查询应用
3. 创建一个购物车组件
4. 实现一个用户认证系统
