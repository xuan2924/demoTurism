# Vue.js教程

## Vue.js简介

Vue.js是一个渐进式JavaScript框架，用于构建用户界面。它易于上手，同时也能支持复杂的单页应用开发。

### Vue.js特点

- **渐进式框架**：可以逐步采用
- **响应式数据绑定**：数据变化自动更新视图
- **组件化开发**：UI拆分为独立组件
- **虚拟DOM**：提高渲染性能
- **丰富的生态系统**：Vue Router、Vuex、Pinia等

## 安装和配置

### 1. 创建Vue项目

```bash
# 使用npm创建Vue项目
npm create vue@latest

# 按照提示选择配置
# ✔ Add TypeScript? No
# ✔ Add JSX Support? No
# ✔ Add Vue Router? Yes
# ✔ Add Pinia? Yes
# ✔ Add Vitest? Yes
# ✔ Add ESLint? Yes

# 进入项目目录
cd my-project

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 2. 项目结构

```
my-project/
├── node_modules/
├── public/
├── src/
│   ├── assets/
│   ├── components/
│   ├── router/
│   ├── stores/
│   ├── views/
│   ├── App.vue
│   └── main.js
├── index.html
├── package.json
└── vite.config.js
```

## 组件基础

### 单文件组件

```vue
<!-- src/components/HelloWorld.vue -->
<template>
  <div class="hello">
    <h1>{{ msg }}</h1>
    <p>欢迎学习Vue.js</p>
  </div>
</template>

<script>
export default {
  name: 'HelloWorld',
  props: {
    msg: String
  }
}
</script>

<style scoped>
.hello {
  text-align: center;
}
</style>
```

### 组合式API

```vue
<!-- src/components/Counter.vue -->
<template>
  <div>
    <p>计数: {{ count }}</p>
    <button @click="increment">增加</button>
    <button @click="decrement">减少</button>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const count = ref(0)

const increment = () => {
  count.value++
}

const decrement = () => {
  count.value--
}
</script>
```

## 数据绑定

### 文本插值

```vue
<template>
  <div>
    <p>{{ message }}</p>
    <p>{{ count + 1 }}</p>
    <p>{{ ok ? '是' : '否' }}</p>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const message = ref('Hello, Vue!')
const count = ref(0)
const ok = ref(true)
</script>
```

### v-model双向绑定

```vue
<template>
  <div>
    <input v-model="message" placeholder="输入消息">
    <p>消息: {{ message }}</p>

    <select v-model="selected">
      <option disabled value="">请选择</option>
      <option>A</option>
      <option>B</option>
      <option>C</option>
    </select>
    <p>选中: {{ selected }}</p>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const message = ref('')
const selected = ref('')
</script>
```

### methods方法

```vue
<template>
  <div>
    <button @click="greet">问候</button>
    <button @click="say('Hello')">说Hello</button>
  </div>
</template>

<script setup>
const greet = () => {
  alert('Hello, Vue!')
}

const say = (msg) => {
  alert(msg)
}
</script>
```

## 条件渲染

```vue
<template>
  <div>
    <div v-if="type === 'A'">A类</div>
    <div v-else-if="type === 'B'">B类</div>
    <div v-else>其他</div>

    <div v-show="isVisible">显示/隐藏</div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const type = ref('A')
const isVisible = ref(true)
</script>
```

## 列表渲染

```vue
<template>
  <ul>
    <li v-for="(item, index) in items" :key="index">
      {{ index }} - {{ item }}
    </li>
  </ul>
</template>

<script setup>
import { ref } from 'vue'

const items = ref(['苹果', '香蕉', '橙子'])
</script>
```

## 生命周期钩子

```vue
<script setup>
import { ref, onMounted, onUpdated, onUnmounted } from 'vue'

const data = ref(null)

onMounted(() => {
  console.log('组件已挂载')
  // 可以进行DOM操作或数据获取
  fetchData()
})

onUpdated(() => {
  console.log('组件已更新')
})

onUnmounted(() => {
  console.log('组件已卸载')
  // 清理工作
})

const fetchData = async () => {
  // 模拟数据获取
  data.value = { name: '张三', age: 25 }
}
</script>
```

## 计算属性

```vue
<template>
  <div>
    <p>原始消息: {{ message }}</p>
    <p>反转消息: {{ reversedMessage }}</p>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const message = ref('Hello, Vue!')

const reversedMessage = computed(() => {
  return message.value.split('').reverse().join('')
})
</script>
```

## 侦听器

```vue
<template>
  <div>
    <input v-model="question" placeholder="输入问题">
    <p>{{ answer }}</p>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const question = ref('')
const answer = ref('等待你提出问题...')

watch(question, (newQuestion) => {
  if (newQuestion.includes('?')) {
    answer.value = '思考中...'
    // 模拟异步操作
    setTimeout(() => {
      answer.value = '这是一个好问题!'
    }, 1000)
  }
})
</script>
```

## 组件通信

### Props

```vue
<!-- 父组件 -->
<template>
  <ChildComponent :message="parentMessage" />
</template>

<script setup>
import { ref } from 'vue'
import ChildComponent from './ChildComponent.vue'

const parentMessage = ref('来自父组件的消息')
</script>
```

```vue
<!-- 子组件 -->
<template>
  <div>
    <p>{{ message }}</p>
  </div>
</template>

<script setup>
defineProps({
  message: String
})
</script>
```

### Emits

```vue
<!-- 子组件 -->
<template>
  <button @click="$emit('update', newValue)">更新</button>
</template>

<script setup>
const newValue = '新值'
</script>
```

```vue
<!-- 父组件 -->
<template>
  <ChildComponent @update="handleUpdate" />
</template>

<script setup>
import ChildComponent from './ChildComponent.vue'

const handleUpdate = (value) => {
  console.log('收到更新:', value)
}
</script>
```

## 练习题

1. 创建一个待办事项应用
2. 实现一个购物车组件
3. 创建一个用户登录表单
4. 实现一个数据可视化仪表板
