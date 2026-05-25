# Python Web 框架指南

## Flask

轻量级Web框架，适合小型项目和API开发。

### 快速开始

```python
from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route('/')
def index():
    return jsonify({"message": "Hello, World!"})

@app.route('/api/users', methods=['GET'])
def get_users():
    users = [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"},
    ]
    return jsonify(users)

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    return jsonify({"status": "created", "user": data}), 201

if __name__ == '__main__':
    app.run(debug=True)
```

### 路由和视图函数

```python
@app.route('/users/<int:user_id>')
def get_user(user_id):
    return jsonify({"id": user_id})

@app.route('/search')
def search():
    query = request.args.get('q', '')
    return jsonify({"query": query})
```

### 蓝图 (Blueprint) 组织大型应用

```python
# api/users.py
from flask import Blueprint

users_bp = Blueprint('users', __name__, url_prefix='/api/users')

@users_bp.route('/')
def list_users():
    return jsonify([])

# app.py
from api.users import users_bp
app.register_blueprint(users_bp)
```

### 适用场景
- RESTful API 开发
- 微服务
- 原型开发和小型项目
- 学习 Web 开发入门

## Django

全功能Web框架，适合大型项目和快速开发。

### 项目结构

```
myproject/
    manage.py
    myproject/
        __init__.py
        settings.py
        urls.py
        wsgi.py
    apps/
        users/
            __init__.py
            models.py
            views.py
            urls.py
            serializers.py
```

### 模型定义

```python
# apps/users/models.py
from django.db import models

class User(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.username
```

### 视图和路由

```python
# apps/users/views.py
from django.http import JsonResponse
from django.views import View
from .models import User

class UserListView(View):
    def get(self, request):
        users = list(User.objects.values('id', 'username', 'email'))
        return JsonResponse(users, safe=False)

    def post(self, request):
        # 处理创建用户
        return JsonResponse({"status": "created"}, status=201)

# apps/users/urls.py
from django.urls import path
from .views import UserListView

urlpatterns = [
    path('users/', UserListView.as_view()),
]
```

### Django REST Framework (DRF)

```python
from rest_framework import serializers, viewsets
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'created_at']

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
```

### 适用场景
- 大型企业级应用
- 内容管理系统 (CMS)
- 需要快速开发的项目
- 需要完善后台管理的项目

## FastAPI

现代、高性能的Web框架，基于Python类型提示。

### 快速开始

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

class UserCreate(BaseModel):
    username: str
    email: str
    age: Optional[int] = None

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

# 模拟数据库
users_db = {}

@app.get("/")
async def root():
    return {"message": "Hello, World!"}

@app.post("/api/users", response_model=UserResponse)
async def create_user(user: UserCreate):
    user_id = len(users_db) + 1
    user_data = {"id": user_id, **user.dict()}
    users_db[user_id] = user_data
    return user_data

@app.get("/api/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return users_db[user_id]
```

### Pydantic 数据验证

```python
from pydantic import BaseModel, validator, EmailStr

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    age: int

    @validator('username')
    def username_must_be_alphanumeric(cls, v):
        if not v.isalnum():
            raise ValueError('用户名必须是字母和数字')
        return v

    @validator('age')
    def age_must_be_positive(cls, v):
        if v < 0 or v > 150:
            raise ValueError('年龄必须在0-150之间')
        return v
```

### 异步支持

```python
import httpx

@app.get("/api/external-data")
async def get_external_data():
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.example.com/data")
        return response.json()
```

### 适用场景
- 高性能 API 开发
- 微服务架构
- 需要自动API文档的项目
- 异步编程场景

## 框架选择建议

| 需求 | 推荐框架 |
|------|----------|
| 高性能异步API | FastAPI（首选） |
| 大型企业应用 | Django |
| 自动API文档 | FastAPI |
| 带数据库的Web API | FastAPI + SQLAlchemy + MySQL |
| 完善的后台管理 | Django |
| 快速原型开发 | FastAPI 或 Django |
