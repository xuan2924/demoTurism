#!/usr/bin/env python3
"""
测试数据库连接
"""

from sqlalchemy import create_engine, text
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger(__name__)

def test_connection():
    """测试不同的数据库连接配置"""
    configs = [
        "mysql+pymysql://root@localhost:3306/tourism_db",  # 无密码
        "mysql+pymysql://root:password@localhost:3306/tourism_db",  # 默认密码
        "mysql+pymysql://root:123456@localhost:3306/tourism_db",  # 常见密码
        "mysql+pymysql://root:@localhost:3306/tourism_db",  # 空密码
    ]
    
    for config in configs:
        try:
            log.info(f"尝试连接: {config.split('@')[0]}@localhost...")
            engine = create_engine(config)
            with engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                log.info(f"连接成功! 配置: {config}")
                return config
        except Exception as e:
            log.warning(f"连接失败: {e}")
    
    log.error("所有连接配置都失败了")
    return None

if __name__ == "__main__":
    test_connection()
