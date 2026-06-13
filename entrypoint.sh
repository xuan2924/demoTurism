#!/bin/bash
set -e

# 等待 MySQL 启动
echo "Waiting for MySQL to start..."
for i in $(seq 1 60); do
    if mysqladmin ping -h localhost -uroot --silent 2>/dev/null; then
        echo "MySQL is ready."
        break
    fi
    sleep 1
done

# 设置 root 密码并授权 TCP 访问
echo "Setting MySQL root password..."
mysql -uroot -e "
    ALTER USER 'root'@'localhost' IDENTIFIED BY '123456';
    CREATE USER IF NOT EXISTS 'root'@'127.0.0.1' IDENTIFIED BY '123456';
    GRANT ALL PRIVILEGES ON *.* TO 'root'@'127.0.0.1' WITH GRANT OPTION;
    FLUSH PRIVILEGES;
" 2>/dev/null || true

# 初始化数据库和种子数据
echo "Initializing database..."
cd /app && python Database/db_init.py

# 启动后端
echo "Starting backend..."
exec python -m uvicorn Backend.main:app --host 0.0.0.0 --port 8001
