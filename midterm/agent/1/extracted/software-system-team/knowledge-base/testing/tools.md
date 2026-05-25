# 测试工具指南

## Python测试工具

### pytest
```python
# 安装
pip install pytest

# 基本使用
def test_example():
    assert 1 + 1 == 2

# 运行测试
pytest test_example.py -v
```

### unittest
```python
import unittest

class TestExample(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(1 + 1, 2)

if __name__ == '__main__':
    unittest.main()
```

## JavaScript测试工具

### Jest
```javascript
// 安装
npm install --save-dev jest

// 基本使用
test('adds 1 + 2 to equal 3', () => {
    expect(1 + 2).toBe(3);
});

// 运行测试
npm test
```

### Mocha
```javascript
// 安装
npm install --save-dev mocha

// 基本使用
const assert = require('assert');

describe('Array', function() {
    describe('#indexOf()', function() {
        it('should return -1 when the value is not present', function() {
            assert.equal([1, 2, 3].indexOf(4), -1);
        });
    });
});
```

## 代码质量工具

### ESLint (JavaScript)
```bash
# 安装
npm install eslint --save-dev

# 配置
npx eslint --init

# 使用
npx eslint yourfile.js
```

### Pylint (Python)
```bash
# 安装
pip install pylint

# 使用
pylint yourfile.py
```
