"""
后端项目设置脚本
自动化环境配置和依赖安装
"""

import os
import sys
import subprocess
import mysql.connector
from mysql.connector import Error

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ 是必需的")
        sys.exit(1)
    print(f"✓ Python版本: {sys.version}")

def install_dependencies():
    """安装依赖包"""
    print("正在安装依赖包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ 依赖包安装完成")
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖包安装失败: {e}")
        sys.exit(1)

def setup_database():
    """设置数据库"""
    print("正在配置数据库...")
    
    # 默认数据库配置
    db_config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'password',
        'charset': 'utf8mb4'
    }
    
    try:
        # 连接MySQL服务器
        connection = mysql.connector.connect(**db_config)
        cursor = connection.cursor()
        
        # 创建数据库
        cursor.execute("CREATE DATABASE IF NOT EXISTS tourism_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("✓ 数据库创建成功")
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"❌ 数据库配置失败: {e}")
        print("请确保MySQL已安装并运行，或手动创建数据库")
        return False
    
    return True

def create_env_file():
    """创建环境变量文件"""
    env_file = ".env"
    if not os.path.exists(env_file):
        print("正在创建环境变量文件...")
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write("""# 数据库配置
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/tourism_db

# JWT配置
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=43200

# Redis配置
REDIS_URL=redis://localhost:6379/0

# API配置
API_V1_STR=/api/v1
PROJECT_NAME=个性化旅游系统

# CORS配置
BACKEND_CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]

# 分页配置
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100
""")
        print("✓ 环境变量文件创建成功")
    else:
        print("✓ 环境变量文件已存在")

def main():
    """主设置流程"""
    print("🚀 开始设置个性化旅游系统后端...\n")
    
    # 检查Python版本
    check_python_version()
    
    # 安装依赖
    install_dependencies()
    
    # 设置数据库
    if setup_database():
        # 创建环境变量文件
        create_env_file()
        #
        print("\n🎉 设置完成！")
        print("\n下一步:")
        print("1. 运行 'python seed_db.py' 创建示例数据")
        print("2. 运行 'python main.py' 启动服务")
        print("3. 访问 http://localhost:8000/docs 查看API文档")
        
    else:
        print("\n⚠️  数据库设置失败，请手动配置后重试")

if __name__ == "__main__":
    main()
