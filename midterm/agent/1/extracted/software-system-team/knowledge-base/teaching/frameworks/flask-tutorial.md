# Flask教程

## Flask简介

Flask是一个轻量级的Python Web框架，被称为"微框架"。它简单灵活，适合小型项目和API开发。

### Flask特点

- **轻量级**：核心简单，易于扩展
- **灵活自由**：不限制项目结构
- **扩展丰富**：大量第三方扩展
- **易于学习**：文档清晰，入门简单
- **适合API**：天然适合RESTful API开发

## 安装和配置

### 1. 安装Flask

```bash
# 使用pip安装
pip install flask

# 验证安装
python -c "import flask; print(flask.__version__)"
```

### 2. 创建项目

```python
# app.py
from flask import Flask

app = Flask(__name__)

@app.route('/')
def index():
    return 'Hello, World!'

if __name__ == '__main__':
    app.run(debug=True)
```

### 3. 运行应用

```bash
# 运行应用
python app.py

# 或者使用flask命令
export FLASK_APP=app.py
export FLASK_ENV=development
flask run
```

## 基本应用

### 路由和视图

```python
from flask import Flask, jsonify, request

app = Flask(__name__)

# 基本路由
@app.route('/')
def index():
    return 'Hello, World!'

# 带参数的路由
@app.route('/user/<username>')
def user_profile(username):
    return f'用户: {username}'

# 带类型转换的路由
@app.route('/post/<int:post_id>')
def post_detail(post_id):
    return f'文章ID: {post_id}'

# 多个HTTP方法
@app.route('/api/data', methods=['GET', 'POST'])
def handle_data():
    if request.method == 'GET':
        return jsonify({'data': []})
    elif request.method == 'POST':
        data = request.get_json()
        return jsonify({'status': 'created', 'data': data}), 201
```

## 路由和请求处理

### 动态路由

```python
@app.route('/user/<username>')
def user_profile(username):
    return f'用户: {username}'

@app.route('/post/<int:post_id>')
def post_detail(post_id):
    return f'文章ID: {post_id}'

@app.route('/path/<path:subpath>')
def show_subpath(subpath):
    return f'子路径: {subpath}'
```

### 请求处理

```python
from flask import request

@app.route('/login', methods=['POST'])
def login():
    # 获取JSON数据
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    # 获取表单数据
    # username = request.form.get('username')
    # password = request.form.get('password')

    # 获取查询参数
    # page = request.args.get('page', 1, type=int)

    return jsonify({'message': f'欢迎, {username}!'})
```

### 错误处理

```python
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500
```

## 模板渲染

### 配置模板

```python
from flask import render_template

@app.route('/hello/<name>')
def hello(name):
    return render_template('hello.html', name=name)
```

### 创建模板

```html
<!-- templates/hello.html -->
<!DOCTYPE html>
<html>
<head>
    <title>Hello</title>
</head>
<body>
    <h1>Hello, {{ name }}!</h1>
</body>
</html>
```

### 模板继承

```html
<!-- templates/base.html -->
<!DOCTYPE html>
<html>
<head>
    <title>{% block title %}{% endblock %}</title>
</head>
<body>
    <nav>
        <a href="/">首页</a>
        <a href="/about">关于</a>
    </nav>
    <div class="content">
        {% block content %}{% endblock %}
    </div>
</body>
</html>
```

```html
<!-- templates/index.html -->
{% extends "base.html" %}

{% block title %}首页{% endblock %}

{% block content %}
<h1>欢迎来到首页</h1>
<p>这是一个Flask应用</p>
{% endblock %}
```

## 数据库集成

### 使用SQLAlchemy

```python
from flask_sqlalchemy import SQLAlchemy

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    def __repr__(self):
        return f'<User {self.username}>'

# 创建数据库表
with app.app_context():
    db.create_all()
```

### CRUD操作

```python
# 创建
@app.route('/user', methods=['POST'])
def create_user():
    data = request.get_json()
    user = User(username=data['username'], email=data['email'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': '用户创建成功'}), 201

# 读取
@app.route('/user/<int:user_id>')
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify({'username': user.username, 'email': user.email})

# 更新
@app.route('/user/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    user.username = data.get('username', user.username)
    user.email = data.get('email', user.email)
    db.session.commit()
    return jsonify({'message': '用户更新成功'})

# 删除
@app.route('/user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': '用户删除成功'})
```

## 练习题

1. 创建一个简单的RESTful API
2. 实现用户认证系统
3. 创建一个文件上传服务
4. 实现一个简单的博客系统
