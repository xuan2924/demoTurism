# Django教程

## Django简介

Django是一个高级Python Web框架，鼓励快速开发和简洁、实用的设计。它遵循MVC（模型-视图-控制器）架构模式，被称为"电池全包含"的框架。

### Django特点

- **快速开发**：内置大量常用功能
- **安全性高**：内置安全防护机制
- **可扩展性**：支持大型项目开发
- **ORM支持**：强大的数据库抽象层
- **完善的文档**：详细的官方文档

## 安装和配置

### 1. 安装Django

```bash
# 使用pip安装
pip install django

# 验证安装
python -m django --version
```

### 2. 创建项目

```bash
# 创建Django项目
django-admin startproject myproject

# 进入项目目录
cd myproject

# 创建应用
python manage.py startapp myapp
```

### 3. 项目结构

```
myproject/
├── manage.py
├── myproject/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── myapp/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── tests.py
    └── views.py
```

## 模型定义

### 创建模型

```python
# myapp/models.py
from django.db import models

class Article(models.Model):
    """文章模型"""
    title = models.CharField(max_length=200, verbose_name="标题")
    content = models.TextField(verbose_name="内容")
    author = models.ForeignKey(
        'auth.User',
        on_delete=models.CASCADE,
        verbose_name="作者"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    is_published = models.BooleanField(default=False, verbose_name="是否发布")

    class Meta:
        verbose_name = "文章"
        verbose_name_plural = "文章"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Category(models.Model):
    """分类模型"""
    name = models.CharField(max_length=100, verbose_name="分类名称")
    description = models.TextField(blank=True, verbose_name="描述")

    class Meta:
        verbose_name = "分类"
        verbose_name_plural = "分类"

    def __str__(self):
        return self.name
```

### 数据库迁移

```bash
# 创建迁移文件
python manage.py makemigrations

# 执行迁移
python manage.py migrate

# 查看迁移状态
python manage.py showmigrations
```

## 视图和URL

### 创建视图

```python
# myapp/views.py
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import Article

def article_list(request):
    """文章列表视图"""
    articles = Article.objects.filter(is_published=True)
    return render(request, 'myapp/article_list.html', {'articles': articles})

def article_detail(request, pk):
    """文章详情视图"""
    article = get_object_or_404(Article, pk=pk)
    return render(request, 'myapp/article_detail.html', {'article': article})

def article_api(request):
    """文章API视图"""
    articles = list(Article.objects.values('id', 'title', 'created_at'))
    return JsonResponse({'articles': articles})
```

### 配置URL

```python
# myapp/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.article_list, name='article_list'),
    path('article/<int:pk>/', views.article_detail, name='article_detail'),
    path('api/articles/', views.article_api, name='article_api'),
]
```

```python
# myproject/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('myapp.urls')),
]
```

## 模板

### 创建模板

```html
<!-- myapp/templates/myapp/article_list.html -->
<!DOCTYPE html>
<html>
<head>
    <title>文章列表</title>
</head>
<body>
    <h1>文章列表</h1>

    {% for article in articles %}
    <article>
        <h2><a href="{% url 'article_detail' article.pk %}">{{ article.title }}</a></h2>
        <p>作者: {{ article.author.username }}</p>
        <p>发布时间: {{ article.created_at|date:"Y-m-d H:i" }}</p>
        <p>{{ article.content|truncatewords:50 }}</p>
    </article>
    {% empty %}
    <p>暂无文章</p>
    {% endfor %}
</body>
</html>
```

```html
<!-- myapp/templates/myapp/article_detail.html -->
<!DOCTYPE html>
<html>
<head>
    <title>{{ article.title }}</title>
</head>
<body>
    <article>
        <h1>{{ article.title }}</h1>
        <p>作者: {{ article.author.username }}</p>
        <p>发布时间: {{ article.created_at|date:"Y-m-d H:i" }}</p>
        <div>{{ article.content|linebreaks }}</div>
    </article>
    <a href="{% url 'article_list' %}">返回列表</a>
</body>
</html>
```

## 管理后台

### 注册模型

```python
# myapp/admin.py
from django.contrib import admin
from .models import Article, Category

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at', 'is_published')
    list_filter = ('is_published', 'created_at')
    search_fields = ('title', 'content')
    list_editable = ('is_published',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
```

### 创建超级用户

```bash
python manage.py createsuperuser
```

## 练习题

1. 创建一个博客系统
2. 实现用户认证系统
3. 创建一个RESTful API
4. 实现文件上传功能
