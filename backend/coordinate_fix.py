"""
坐标修正脚本 - 将数据库中的GCJ-02/BD-09坐标转换为WGS84
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.database import engine
from sqlalchemy import text
from utils.coordinate_converter import CoordinateConverter
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def detect_coordinate_system():
    """检测数据库中使用的坐标系"""
    conn = engine.connect()
    
    try:
        # 获取几个知名景点的坐标进行检测
        result = conn.execute(text("""
            SELECT id, name, lat, lng 
            FROM scenic_area 
            WHERE name LIKE '%故宫%' OR name LIKE '%天安门%' OR name LIKE '%颐和园%'
            LIMIT 3
        """))
        rows = result.fetchall()
        
        if not rows:
            # 如果没有知名景点，获取前几个
            result = conn.execute(text("""
                SELECT id, name, lat, lng 
                FROM scenic_area 
                WHERE lat IS NOT NULL AND lng IS NOT NULL 
                LIMIT 3
            """))
            rows = result.fetchall()
        
        print("=== 坐标系检测 ===")
        
        for row in rows:
            place_id, name, lat, lng = row
            print(f"\n检测景点: {name} (ID: {place_id})")
            print(f"数据库坐标: {lat}, {lng}")
            
            # 假设这是GCJ-02，转换为WGS84
            wgs84_from_gcj02 = CoordinateConverter.gcj02_to_wgs84(lat, lng)
            print(f"如果GCJ-02->WGS84: {wgs84_from_gcj02[0]}, {wgs84_from_gcj02[1]}")
            
            # 假设这是BD-09，转换为WGS84
            wgs84_from_bd09 = CoordinateConverter.bd09_to_wgs84(lat, lng)
            print(f"如果BD-09->WGS84: {wgs84_from_bd09[0]}, {wgs84_from_bd09[1]}")
            
            # 计算偏移量来判断
            gcj02_offset = abs(lat - wgs84_from_gcj02[0]) + abs(lng - wgs84_from_gcj02[1])
            bd09_offset = abs(lat - wgs84_from_bd09[0]) + abs(lng - wgs84_from_bd09[1])
            
            print(f"GCJ-02偏移量: {gcj02_offset:.6f}")
            print(f"BD-09偏移量: {bd09_offset:.6f}")
            
            if gcj02_offset > bd09_offset:
                print("→ 可能是BD-09坐标系")
            else:
                print("→ 可能是GCJ-02坐标系")
        
    finally:
        conn.close()

def convert_coordinates_to_wgs84(source_crs='gcj02'):
    """将数据库坐标转换为WGS84"""
    conn = engine.connect()
    
    try:
        # 获取所有需要转换的坐标
        result = conn.execute(text("""
            SELECT id, name, lat, lng 
            FROM scenic_area 
            WHERE lat IS NOT NULL AND lng IS NOT NULL
        """))
        rows = result.fetchall()
        
        print(f"\n=== 开始转换坐标系 ({source_crs.upper()} -> WGS84) ===")
        print(f"需要转换的景点数量: {len(rows)}")
        
        converted_count = 0
        
        for row in rows:
            place_id, name, lat, lng = row
            
            if source_crs == 'gcj02':
                new_lat, new_lng = CoordinateConverter.gcj02_to_wgs84(lat, lng)
            elif source_crs == 'bd09':
                new_lat, new_lng = CoordinateConverter.bd09_to_wgs84(lat, lng)
            else:
                print(f"不支持的坐标系: {source_crs}")
                return
            
            # 更新数据库
            conn.execute(text("""
                UPDATE scenic_area 
                SET lat = :new_lat, lng = :new_lng 
                WHERE id = :place_id
            """), {
                'new_lat': new_lat,
                'new_lng': new_lng,
                'place_id': place_id
            })
            
            converted_count += 1
            
            if converted_count % 10 == 0:
                print(f"已转换 {converted_count}/{len(rows)} 个景点")
        
        conn.commit()
        print(f"转换完成! 共转换 {converted_count} 个景点")
        
    except Exception as e:
        conn.rollback()
        print(f"转换失败: {e}")
        raise
    finally:
        conn.close()

def backup_coordinates():
    """备份原始坐标"""
    conn = engine.connect()
    
    try:
        result = conn.execute(text("""
            SELECT id, name, lat, lng 
            FROM scenic_area 
            WHERE lat IS NOT NULL AND lng IS NOT NULL
        """))
        rows = result.fetchall()
        
        with open('coordinate_backup.csv', 'w', encoding='utf-8') as f:
            f.write('id,name,lat,lng\n')
            for row in rows:
                f.write(f"{row[0]},{row[1]},{row[2]},{row[3]}\n")
        
        print(f"已备份 {len(rows)} 个景点坐标到 coordinate_backup.csv")
        
    finally:
        conn.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == "backup":
            backup_coordinates()
        elif command == "gcj02":
            backup_coordinates()
            convert_coordinates_to_wgs84('gcj02')
        elif command == "bd09":
            backup_coordinates()
            convert_coordinates_to_wgs84('bd09')
        else:
            print("未知命令:", command)
    else:
        print("=== 坐标系修正工具 ===")
        print("1. 检测坐标系")
        print("2. 备份原始坐标")
        print("3. 转换坐标")
        print()
        
        # 检测坐标系
        detect_coordinate_system()
        
        # 询问用户是否继续
        print("\n请根据检测结果确认数据源坐标系:")
        print("1. 如果是GCJ-02坐标系（高德/腾讯数据），运行: python coordinate_fix.py gcj02")
        print("2. 如果是BD-09坐标系（百度数据），运行: python coordinate_fix.py bd09")
        print("3. 先备份原始数据: python coordinate_fix.py backup")
