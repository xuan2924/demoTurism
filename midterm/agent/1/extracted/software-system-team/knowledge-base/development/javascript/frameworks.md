# JavaScript 框架指南

## React

用于构建用户界面的JavaScript库。

### 组件基础

```jsx
// 函数组件
import React, { useState, useEffect } from 'react';

function UserList() {
    const [users, setUsers] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchUsers();
    }, []);

    const fetchUsers = async () => {
        try {
            const response = await fetch('/api/users');
            const data = await response.json();
            setUsers(data);
        } catch (error) {
            console.error('获取用户失败:', error);
        } finally {
            setLoading(false);
        }
    };

    if (loading) return <div>加载中...</div>;

    return (
        <div>
            <h1>用户列表</h1>
            <ul>
                {users.map(user => (
                    <li key={user.id}>{user.name}</li>
                ))}
            </ul>
        </div>
    );
}

export default UserList;
```

### Hooks 常用模式

```jsx
// 自定义Hook
function useFetch(url) {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const abortController = new AbortController();

        fetch(url, { signal: abortController.signal })
            .then(res => res.json())
            .then(setData)
            .catch(setError)
            .finally(() => setLoading(false));

        return () => abortController.abort();
    }, [url]);

    return { data, loading, error };
}

// 使用自定义Hook
function UserProfile({ userId }) {
    const { data: user, loading, error } = useFetch(`/api/users/${userId}`);

    if (loading) return <Spinner />;
    if (error) return <ErrorMessage error={error} />;
    return <div>{user.name}</div>;
}
```

### 状态管理

```jsx
// 使用Context + useReducer
const AppContext = React.createContext();

const initialState = { user: null, theme: 'light' };

function appReducer(state, action) {
    switch (action.type) {
        case 'SET_USER':
            return { ...state, user: action.payload };
        case 'TOGGLE_THEME':
            return { ...state, theme: state.theme === 'light' ? 'dark' : 'light' };
        default:
            return state;
    }
}

function AppProvider({ children }) {
    const [state, dispatch] = useReducer(appReducer, initialState);
    return (
        <AppContext.Provider value={{ state, dispatch }}>
            {children}
        </AppContext.Provider>
    );
}
```

### 适用场景
- 单页应用 (SPA)
- 复杂交互界面
- 移动端应用 (React Native)
- 大型前端项目

## Vue.js

渐进式JavaScript框架，易于上手。

### 组件基础

```vue
<!-- UserList.vue -->
<template>
  <div>
    <h1>用户列表</h1>
    <ul v-if="!loading">
      <li v-for="user in users" :key="user.id">
        {{ user.name }}
      </li>
    </ul>
    <div v-else>加载中...</div>
  </div>
</template>

<script>
export default {
  name: 'UserList',
  data() {
    return {
      users: [],
      loading: true
    };
  },
  async created() {
    try {
      const response = await fetch('/api/users');
      this.users = await response.json();
    } catch (error) {
      console.error('获取用户失败:', error);
    } finally {
      this.loading = false;
    }
  }
};
</script>
```

### Composition API (Vue 3)

```vue
<template>
  <div>
    <h1>{{ title }}</h1>
    <p>计数: {{ count }}</p>
    <button @click="increment">增加</button>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';

const count = ref(0);
const title = ref('Vue 3 示例');

const doubled = computed(() => count.value * 2);

function increment() {
    count.value++;
}

onMounted(() => {
    console.log('组件已挂载');
});
</script>
```

### 适用场景
- 中小型项目
- 快速原型开发
- 渐进式迁移旧项目
- 需要低学习成本的团队

## Express.js

Node.js Web应用框架。

### 基础路由

```javascript
const express = require('express');
const app = express();
const PORT = process.env.PORT || 3000;

// 中间件
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// 路由
app.get('/', (req, res) => {
    res.json({ message: 'Hello, World!' });
});

app.get('/api/users', (req, res) => {
    const users = [
        { id: 1, name: 'Alice' },
        { id: 2, name: 'Bob' },
    ];
    res.json(users);
});

app.post('/api/users', (req, res) => {
    const user = req.body;
    res.status(201).json({ status: 'created', user });
});

app.listen(PORT, () => {
    console.log(`服务器运行在端口 ${PORT}`);
});
```

### 中间件

```javascript
// 日志中间件
function logger(req, res, next) {
    console.log(`${req.method} ${req.url} - ${new Date().toISOString()}`);
    next();
}

// 认证中间件
function authenticate(req, res, next) {
    const token = req.headers.authorization;
    if (!token) {
        return res.status(401).json({ error: '未授权' });
    }
    // 验证token逻辑
    next();
}

// 错误处理中间件
function errorHandler(err, req, res, next) {
    console.error(err.stack);
    res.status(500).json({ error: '服务器内部错误' });
}

app.use(logger);
app.use('/api/admin', authenticate);
app.use(errorHandler);
```

### RESTful API 路由组织

```javascript
// routes/users.js
const router = express.Router();

router.get('/', listUsers);
router.get('/:id', getUser);
router.post('/', createUser);
router.put('/:id', updateUser);
router.delete('/:id', deleteUser);

// app.js
app.use('/api/users', userRouter);
```

### 适用场景
- RESTful API 服务
- 微服务后端
- 实时应用 (配合 Socket.io)
- 全栈开发 (配合前端框架)

## 框架选择建议

| 需求 | 推荐框架 |
|------|----------|
| 复杂单页应用 | React |
| 快速上手/中小型项目 | Vue.js |
| API 服务 | Express.js |
| 企业级前端 | React + Next.js |
| 移动端开发 | React Native 或 Vue + uniapp |
| 全栈开发 | Express.js + React/Vue |
