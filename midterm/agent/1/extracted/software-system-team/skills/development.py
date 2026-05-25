# skills/development.py
"""
代码开发与调试skill
负责代码框架生成和代码调试分析
"""


def generate_code_framework(project_type, language):
    """
    根据项目类型和语言生成代码框架

    Args:
        project_type: 项目类型（如 web_api, cli, api, react_app 等）
        language: 编程语言（python, javascript）

    Returns:
        dict: 文件名到文件内容的映射字典
    """
    if language == "python":
        return generate_python_framework(project_type)
    elif language == "javascript":
        return generate_javascript_framework(project_type)
    else:
        return {}


def generate_python_framework(project_type):
    """
    生成Python项目框架

    Args:
        project_type: 项目类型

    Returns:
        dict: 文件名到文件内容的映射字典
    """
    if project_type == "web_api":
        return {
            "main.py": (
                "from fastapi import FastAPI, HTTPException\n"
                "from pydantic import BaseModel\n"
                "from typing import List, Optional\n"
                "\n"
                "app = FastAPI(title=\"Web API\")\n"
                "\n"
                "\n"
                "class ItemCreate(BaseModel):\n"
                "    name: str\n"
                "    description: Optional[str] = None\n"
                "\n"
                "\n"
                "class ItemResponse(BaseModel):\n"
                "    id: int\n"
                "    name: str\n"
                "    description: Optional[str] = None\n"
                "\n"
                "\n"
                "items_db: dict[int, dict] = {}\n"
                "\n"
                "\n"
                "@app.get('/')\n"
                "async def root():\n"
                '    return {"message": "Hello, World!"}\n'
                "\n"
                "\n"
                "@app.get('/api/items', response_model=List[ItemResponse])\n"
                "async def get_items():\n"
                "    return list(items_db.values())\n"
                "\n"
                "\n"
                "@app.post('/api/items', response_model=ItemResponse, status_code=201)\n"
                "async def create_item(item: ItemCreate):\n"
                "    item_id = len(items_db) + 1\n"
                "    item_data = {\"id\": item_id, **item.model_dump()}\n"
                "    items_db[item_id] = item_data\n"
                "    return item_data\n"
                "\n"
                "\n"
                "@app.get('/api/items/{item_id}', response_model=ItemResponse)\n"
                "async def get_item(item_id: int):\n"
                "    if item_id not in items_db:\n"
                '        raise HTTPException(status_code=404, detail="Item not found")\n'
                "    return items_db[item_id]\n"
                "\n"
                "\n"
                "if __name__ == '__main__':\n"
                "    import uvicorn\n"
                "    uvicorn.run(app, host='0.0.0.0', port=8000)\n"
            ),
            "requirements.txt": "fastapi>=0.100.0\nuvicorn>=0.23.0\n",
        }
    elif project_type == "web_api_with_db":
        return {
            "main.py": (
                "from fastapi import FastAPI, HTTPException, Depends\n"
                "from pydantic import BaseModel\n"
                "from typing import List, Optional\n"
                "from sqlalchemy.orm import Session\n"
                "from database import get_db, engine\n"
                "import models\n"
                "\n"
                "models.Base.metadata.create_all(bind=engine)\n"
                "\n"
                "app = FastAPI(title=\"Web API with MySQL\")\n"
                "\n"
                "\n"
                "class ItemCreate(BaseModel):\n"
                "    name: str\n"
                "    description: Optional[str] = None\n"
                "\n"
                "\n"
                "class ItemResponse(BaseModel):\n"
                "    id: int\n"
                "    name: str\n"
                "    description: Optional[str] = None\n"
                "\n"
                "    class Config:\n"
                "        from_attributes = True\n"
                "\n"
                "\n"
                "@app.get('/')\n"
                "async def root():\n"
                '    return {"message": "Hello, World!"}\n'
                "\n"
                "\n"
                "@app.get('/api/items', response_model=List[ItemResponse])\n"
                "async def get_items(db: Session = Depends(get_db)):\n"
                "    items = db.query(models.Item).all()\n"
                "    return items\n"
                "\n"
                "\n"
                "@app.post('/api/items', response_model=ItemResponse, status_code=201)\n"
                "async def create_item(item: ItemCreate, db: Session = Depends(get_db)):\n"
                "    db_item = models.Item(**item.model_dump())\n"
                "    db.add(db_item)\n"
                "    db.commit()\n"
                "    db.refresh(db_item)\n"
                "    return db_item\n"
                "\n"
                "\n"
                "@app.get('/api/items/{item_id}', response_model=ItemResponse)\n"
                "async def get_item(item_id: int, db: Session = Depends(get_db)):\n"
                "    item = db.query(models.Item).filter(models.Item.id == item_id).first()\n"
                "    if item is None:\n"
                '        raise HTTPException(status_code=404, detail="Item not found")\n'
                "    return item\n"
                "\n"
                "\n"
                "if __name__ == '__main__':\n"
                "    import uvicorn\n"
                "    uvicorn.run(app, host='0.0.0.0', port=8000)\n"
            ),
            "database.py": (
                "from sqlalchemy import create_engine\n"
                "from sqlalchemy.ext.declarative import declarative_base\n"
                "from sqlalchemy.orm import sessionmaker\n"
                "\n"
                "MYSQL_URL = \"mysql+pymysql://user:password@localhost:3306/dbname\"\n"
                "\n"
                "engine = create_engine(MYSQL_URL, pool_pre_ping=True)\n"
                "SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)\n"
                "Base = declarative_base()\n"
                "\n"
                "\n"
                "def get_db():\n"
                "    db = SessionLocal()\n"
                "    try:\n"
                "        yield db\n"
                "    finally:\n"
                "        db.close()\n"
            ),
            "models.py": (
                "from sqlalchemy import Column, Integer, String, Text\n"
                "from database import Base\n"
                "\n"
                "\n"
                "class Item(Base):\n"
                "    __tablename__ = \"items\"\n"
                "\n"
                "    id = Column(Integer, primary_key=True, index=True, autoincrement=True)\n"
                "    name = Column(String(255), nullable=False, index=True)\n"
                "    description = Column(Text, nullable=True)\n"
            ),
            ".env": (
                "MYSQL_HOST=localhost\n"
                "MYSQL_PORT=3306\n"
                "MYSQL_USER=user\n"
                "MYSQL_PASSWORD=password\n"
                "MYSQL_DATABASE=dbname\n"
            ),
            "requirements.txt": "fastapi>=0.100.0\nuvicorn>=0.23.0\nsqlalchemy>=2.0.0\npymysql>=1.1.0\npython-dotenv>=1.0.0\n",
        }
    elif project_type == "cli":
        return {
            "cli.py": (
                "import argparse\n"
                "\n"
                "\n"
                "def main():\n"
                "    parser = argparse.ArgumentParser(description='CLI Application')\n"
                "    parser.add_argument('command', help='Command to execute')\n"
                "    parser.add_argument('--verbose', '-v', action='store_true',\n"
                "                        help='Enable verbose output')\n"
                "    args = parser.parse_args()\n"
                "\n"
                "    if args.verbose:\n"
                "        print(f'Executing: {args.command}')\n"
                "\n"
                "    print(f'Result: {args.command}')\n"
                "\n"
                "\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            ),
            "requirements.txt": "argparse\n",
        }
    else:
        return {
            "main.py": (
                "#!/usr/bin/env python3\n"
                '"""Main application module."""\n'
                "\n"
                "\n"
                "def main():\n"
                '    print("Hello, World!")\n'
                "\n"
                "\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            ),
            "requirements.txt": "",
        }


def generate_javascript_framework(project_type):
    """
    生成JavaScript项目框架

    Args:
        project_type: 项目类型

    Returns:
        dict: 文件名到文件内容的映射字典
    """
    if project_type == "vue_app":
        return {
            "src/App.vue": (
                "<template>\n"
                "  <div id=\"app\">\n"
                "    <h1>{{ title }}</h1>\n"
                "    <p>{{ message }}</p>\n"
                "    <button @click=\"count++\">点击次数: {{ count }}</button>\n"
                "  </div>\n"
                "</template>\n"
                "\n"
                "<script>\n"
                "export default {\n"
                "  name: 'App',\n"
                "  data() {\n"
                "    return {\n"
                "      title: 'Hello Vue!',\n"
                "      message: '欢迎使用Vue.js',\n"
                "      count: 0\n"
                "    }\n"
                "  }\n"
                "}\n"
                "</script>\n"
                "\n"
                "<style scoped>\n"
                "#app {\n"
                "  text-align: center;\n"
                "  margin-top: 60px;\n"
                "}\n"
                "</style>\n"
            ),
            "src/main.js": (
                "import { createApp } from 'vue'\n"
                "import App from './App.vue'\n"
                "\n"
                "createApp(App).mount('#app')\n"
            ),
            "index.html": (
                "<!DOCTYPE html>\n"
                "<html lang=\"zh-CN\">\n"
                "<head>\n"
                "  <meta charset=\"UTF-8\">\n"
                "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n"
                "  <title>Vue App</title>\n"
                "</head>\n"
                "<body>\n"
                "  <div id=\"app\"></div>\n"
                "  <script type=\"module\" src=\"/src/main.js\"></script>\n"
                "</body>\n"
                "</html>\n"
            ),
            "package.json": (
                "{\n"
                '  "name": "vue-app",\n'
                '  "version": "1.0.0",\n'
                '  "private": true,\n'
                '  "scripts": {\n'
                '    "dev": "vite",\n'
                '    "build": "vite build",\n'
                '    "preview": "vite preview"\n'
                "  },\n"
                '  "dependencies": {\n'
                '    "vue": "^3.4.0"\n'
                "  },\n"
                '  "devDependencies": {\n'
                '    "@vitejs/plugin-vue": "^5.0.0",\n'
                '    "vite": "^5.0.0"\n'
                "  }\n"
                "}\n"
            ),
            "vite.config.js": (
                "import { defineConfig } from 'vite'\n"
                "import vue from '@vitejs/plugin-vue'\n"
                "\n"
                "export default defineConfig({\n"
                "  plugins: [vue()]\n"
                "})\n"
            ),
        }
    elif project_type == "react_app":
        return {
            "App.jsx": (
                "import React from 'react';\n"
                "\n"
                "function App() {\n"
                "    return (\n"
                "        <div className=\"App\">\n"
                "            <h1>Hello, React!</h1>\n"
                "        </div>\n"
                "    );\n"
                "}\n"
                "\n"
                "export default App;\n"
            ),
            "index.js": (
                "import React from 'react';\n"
                "import ReactDOM from 'react-dom/client';\n"
                "import App from './App';\n"
                "\n"
                "const root = ReactDOM.createRoot(\n"
                "    document.getElementById('root')\n"
                ");\n"
                "root.render(\n"
                "    <React.StrictMode>\n"
                "        <App />\n"
                "    </React.StrictMode>\n"
                ");\n"
            ),
            "package.json": (
                "{\n"
                '  "name": "react-app",\n'
                '  "version": "1.0.0",\n'
                '  "private": true,\n'
                '  "dependencies": {\n'
                '    "react": "^18.2.0",\n'
                '    "react-dom": "^18.2.0",\n'
                '    "react-scripts": "5.0.1"\n'
                "  },\n"
                '  "scripts": {\n'
                '    "start": "react-scripts start",\n'
                '    "build": "react-scripts build",\n'
                '    "test": "react-scripts test"\n'
                "  }\n"
                "}\n"
            ),
        }
    else:
        return {
            "index.js": (
                "// Main application entry point\n"
                "console.log('Hello, World!');\n"
            ),
            "package.json": (
                "{\n"
                '  "name": "javascript-app",\n'
                '  "version": "1.0.0",\n'
                '  "main": "index.js"\n'
                "}\n"
            ),
        }


def debug_code(code, error_message):
    """
    分析代码错误并提供调试建议

    Args:
        code: 源代码字符串
        error_message: 错误信息

    Returns:
        dict: 包含 error_type, suggestions, code_analysis 的字典
    """
    error_type = _extract_error_type(error_message)
    suggestions = _get_suggestions(error_type, code, error_message)
    code_analysis = _analyze_code(code)

    return {
        "error_type": error_type,
        "suggestions": suggestions,
        "code_analysis": code_analysis,
        "解决方案": suggestions[0] if suggestions else "暂无解决方案",
    }


def _extract_error_type(error_message):
    """从错误信息中提取错误类型"""
    if ":" in error_message:
        return error_message.split(":")[0].strip()
    return error_message.strip()


def _get_suggestions(error_type, code, error_message):
    """根据错误类型返回调试建议"""
    suggestion_map = {
        "ZeroDivisionError": [
            "检查除数是否为零",
            "在除法操作前添加零值检查：if divisor != 0",
            "考虑使用 try/except 捕获 ZeroDivisionError",
        ],
        "SyntaxError": [
            "检查代码中的括号、引号是否配对",
            "检查缩进是否正确",
            "检查是否有遗漏的冒号（如 if/for/def 语句后）",
            "使用IDE的语法检查功能定位问题",
        ],
        "NameError": [
            "检查变量名是否拼写正确",
            "确认变量在使用前已经定义",
            "检查变量的作用域是否正确",
            "确认所需的模块已经导入",
        ],
        "TypeError": [
            "检查操作数的类型是否匹配",
            "确认函数参数的类型和数量正确",
            "必要时进行类型转换（如 str(), int()）",
            "检查是否混淆了不同类型的变量",
        ],
        "KeyError": [
            "检查字典中是否存在该键",
            "使用 dict.get() 方法提供默认值",
            "在访问前使用 'in' 运算符检查键是否存在",
            "检查键的拼写和类型是否正确",
        ],
        "IndexError": [
            "检查列表索引是否超出范围",
            "确认列表不为空",
            "使用 len() 检查列表长度",
            "考虑使用 try/except 捕获 IndexError",
        ],
        "ValueError": [
            "检查传入函数的值是否在有效范围内",
            "确认类型转换的输入值格式正确",
            "检查函数参数的有效性",
        ],
        "AttributeError": [
            "检查对象是否具有该属性或方法",
            "确认对象的类型是否正确",
            "检查属性名的拼写是否正确",
        ],
        "ImportError": [
            "检查模块名是否拼写正确",
            "确认模块已安装（pip install <module>）",
            "检查模块路径是否正确",
        ],
        "FileNotFoundError": [
            "检查文件路径是否正确",
            "确认文件是否存在",
            "检查文件路径的分隔符和大小写",
        ],
        "OperationalError": [
            "检查MySQL服务是否已启动",
            "确认数据库连接字符串（用户名、密码、主机、端口）是否正确",
            "检查数据库是否存在：CREATE DATABASE dbname",
            "确认用户有访问数据库的权限",
            "检查防火墙是否允许3306端口",
        ],
        "IntegrityError": [
            "检查是否违反了唯一性约束（重复的主键或唯一索引）",
            "检查外键约束是否满足",
            "确认NOT NULL字段已提供值",
        ],
    }

    if error_type in suggestion_map:
        return suggestion_map[error_type]

    # 通用建议
    return [
        "仔细阅读错误信息，理解错误类型和位置",
        "检查错误信息中提到的行号附近的代码",
        "使用 print() 语句或调试器逐步排查",
        "搜索错误信息获取更多解决方案",
    ]


def _analyze_code(code):
    """简单分析代码结构"""
    lines = code.split("\n")
    analysis = {
        "total_lines": len(lines),
        "has_functions": any(line.strip().startswith("def ") for line in lines),
        "has_classes": any(line.strip().startswith("class ") for line in lines),
        "has_imports": any(line.strip().startswith(("import ", "from ")) for line in lines),
    }
    return analysis
