# JavaScript 设计模式

## 模块模式 (Module)

使用闭包封装私有状态，暴露公共接口。

```javascript
// 使用IIFE（立即调用函数表达式）
const Counter = (function() {
    // 私有变量
    let count = 0;

    // 私有方法
    function validate(value) {
        return typeof value === 'number' && value >= 0;
    }

    // 公共接口
    return {
        increment(step = 1) {
            if (validate(step)) {
                count += step;
            }
            return count;
        },
        decrement(step = 1) {
            if (validate(step)) {
                count -= step;
            }
            return count;
        },
        getCount() {
            return count;
        },
        reset() {
            count = 0;
            return count;
        }
    };
})();

// 使用
Counter.increment();
console.log(Counter.getCount()); // 1
```

### ES6 模块

```javascript
// utils.js
const privateHelper = () => { /* 私有 */ };

export const formatDate = (date) => {
    return date.toISOString().split('T')[0];
};

export const generateId = () => {
    return Math.random().toString(36).substr(2, 9);
};

// main.js
import { formatDate, generateId } from './utils.js';
```

**适用场景：** 代码组织、封装私有状态、避免全局污染

## 观察者模式 (Observer)

定义对象间一对多的依赖关系。

```javascript
class EventEmitter {
    constructor() {
        this.listeners = {};
    }

    on(event, callback) {
        if (!this.listeners[event]) {
            this.listeners[event] = [];
        }
        this.listeners[event].push(callback);
        return () => this.off(event, callback); // 返回取消订阅函数
    }

    off(event, callback) {
        if (!this.listeners[event]) return;
        this.listeners[event] = this.listeners[event]
            .filter(cb => cb !== callback);
    }

    emit(event, ...args) {
        if (!this.listeners[event]) return;
        this.listeners[event].forEach(callback => callback(...args));
    }

    once(event, callback) {
        const wrapper = (...args) => {
            callback(...args);
            this.off(event, wrapper);
        };
        this.on(event, wrapper);
    }
}

// 使用示例
const emitter = new EventEmitter();
const unsubscribe = emitter.on('data', (data) => {
    console.log('收到数据:', data);
});

emitter.emit('data', { id: 1, name: 'test' });
unsubscribe(); // 取消订阅
```

**适用场景：** 事件处理、组件通信、状态管理、异步流程控制

## 工厂模式 (Factory)

```javascript
// 简单工厂
class UserFactory {
    static create(type, data) {
        switch (type) {
            case 'admin':
                return new AdminUser(data);
            case 'guest':
                return new GuestUser(data);
            default:
                return new RegularUser(data);
        }
    }
}

class AdminUser {
    constructor(data) {
        this.type = 'admin';
        this.permissions = ['read', 'write', 'delete'];
        Object.assign(this, data);
    }
}

class RegularUser {
    constructor(data) {
        this.type = 'regular';
        this.permissions = ['read'];
        Object.assign(this, data);
    }
}

class GuestUser {
    constructor(data) {
        this.type = 'guest';
        this.permissions = [];
        Object.assign(this, data);
    }
}

// 使用
const admin = UserFactory.create('admin', { name: 'Alice' });
const guest = UserFactory.create('guest', { name: 'Bob' });
```

**适用场景：** 对象创建逻辑复杂、需要根据类型创建不同实例

## 单例模式 (Singleton)

```javascript
class Database {
    static #instance = null;

    static getInstance() {
        if (!Database.#instance) {
            Database.#instance = new Database();
        }
        return Database.#instance;
    }

    constructor() {
        if (Database.#instance) {
            throw new Error('使用 Database.getInstance() 获取实例');
        }
        this.connected = false;
    }

    connect() {
        this.connected = true;
        console.log('数据库已连接');
    }
}

// 使用
const db = Database.getInstance();
db.connect();
```

**适用场景：** 全局配置、数据库连接、日志服务

## 策略模式 (Strategy)

```javascript
// 策略对象
const pricingStrategies = {
    regular: (price) => price,
    premium: (price) => price * 0.9,  // 9折
    vip: (price) => price * 0.8,      // 8折
    svip: (price) => price * 0.7,     // 7折
};

class ShoppingCart {
    constructor(pricingStrategy = 'regular') {
        this.items = [];
        this.pricingStrategy = pricingStrategy;
    }

    addItem(item) {
        this.items.push(item);
    }

    setStrategy(strategy) {
        this.pricingStrategy = strategy;
    }

    getTotal() {
        const subtotal = this.items.reduce((sum, item) => sum + item.price, 0);
        const strategy = pricingStrategies[this.pricingStrategy];
        return strategy(subtotal);
    }
}

// 使用
const cart = new ShoppingCart('regular');
cart.addItem({ name: '商品A', price: 100 });
cart.addItem({ name: '商品B', price: 200 });
console.log(cart.getTotal()); // 300

cart.setStrategy('vip');
console.log(cart.getTotal()); // 240
```

**适用场景：** 算法可替换、避免大量if-else、运行时切换策略

## 代理模式 (Proxy)

```javascript
class ApiProxy {
    constructor() {
        this.cache = new Map();
        this.cacheTimeout = 5 * 60 * 1000; // 5分钟缓存
    }

    async fetchData(url) {
        // 检查缓存
        if (this.cache.has(url)) {
            const cached = this.cache.get(url);
            if (Date.now() - cached.timestamp < this.cacheTimeout) {
                console.log('从缓存返回');
                return cached.data;
            }
        }

        // 实际请求
        const response = await fetch(url);
        const data = await response.json();

        // 更新缓存
        this.cache.set(url, {
            data,
            timestamp: Date.now()
        });

        return data;
    }

    clearCache() {
        this.cache.clear();
    }
}

// 使用
const api = new ApiProxy();
const data = await api.fetchData('https://api.example.com/data');
```

**适用场景：** 缓存、访问控制、日志记录、延迟初始化
