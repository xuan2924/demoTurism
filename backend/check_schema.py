#!/usr/bin/env python3
"""
检查数据库表结构
"""

from sqlalchemy import create_engine, text
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger(__name__)

def check_schema():
    """检查数据库表结构"""
    try:
        engine = create_engine("mysql+pymysql://root:123456@localhost:3306/tourism_db")
        
        with engine.connect() as conn:
            # 检查 place 表结构
            result = conn.execute(text("DESCRIBE place"))
            columns = result.fetchall()
            log.info("place 表结构:")
            for col in columns:
                log.info(f"  {col[0]}: {col[1]}")
            
            # 检查 scenic_area 表结构
            result = conn.execute(text("DESCRIBE scenic_area"))
            columns = result.fetchall()
            log.info("\nscenic_area 表结构:")
            for col in columns:
                log.info(f"  {col[0]}: {col[1]}")
                
    except Exception as e:
        log.error(f"检查表结构失败: {e}")
        raise

if __name__ == "__main__":
    check_schema()
