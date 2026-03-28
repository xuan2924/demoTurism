"""
数据库坐标修正脚本
用于检查和修正数据库中的坐标系问题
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

def check_coordinate_system():
    """检查数据库中的坐标系"""
    conn = engine.connect()
    
    try:
        # 获取样本数据
        result = conn.execute(text("""
            SELECT id, name, lat, lng, city 
            FROM scenic_area 
            WHERE lat IS NOT NULL AND lng IS NOT NULL 
            LIMIT 5
        """))
        rows = result.fetchall()
        
        print("=== 数据库坐标检查 ===")
        print("ID\t名称\t\t\t纬度\t\t经度\t\t城市")
        print("-" * 70)
        
        for row in rows:
            place_id, name, lat, lng, city = row
            print(f"{place_id}\t{name[:10]}\t\t{lat}\t{lng}\t{city or '未知'}")
        
        print("\n=== 坐标系分析 ===")
        
        # 测试第一个景点的坐标转换
        if rows:
            sample_row = rows[0]
            sample_lat, sample_lng = sample_row[2], sample_row[3]
            
            print(f"测试景点: {sample_row[1]}")
            print(f"原始坐标: {sample_lat}, {sample_lng}")
            
            # 转换为GCJ-02（如果原始是WGS84）
            gcj02_lat, gcj02_lng = CoordinateConverter.wgs84_to_gcj02(sample_lat, sample_lng)
            print(f"转换为GCJ-02: {gcj02_lat}, {gcj02_lng}")
            
            # 转换为BD-09
            bd09_lat, bd09_lng = CoordinateConverter.wgs84_to_bd09(sample_lat, sample_lng)
            print(f"转换为BD-09: {bd09_lat}, {bd09_lng}")
            
            # 计算偏移量
            lat_offset = gcj02_lat - sample_lat
            lng_offset = gcj02_lng - sample_lng
            print(f"WGS84->GCJ-02偏移: 纬度{lat_offset:.6f}, 经度{lng_offset:.6f}")
            
            # 判断可能的坐标系
            if abs(lat_offset) > 0.001 or abs(lng_offset) > 0.001:
                print("⚠️  数据库坐标可能是WGS84坐标系，需要转换为GCJ-02用于国内地图")
            else:
                print("✅ 数据库坐标可能已经是GCJ-02坐标系")
        
    finally:
        conn.close()

def fix_coordinates_if_needed():
    """如果需要，修正数据库中的坐标系"""
    print("\n=== 坐标修正建议 ===")
    print("1. 如果数据来自高德/腾讯地图，坐标应该是GCJ-02")
    print("2. 如果数据来自百度地图，坐标应该是BD-09") 
    print("3. 如果数据来自GPS/OpenStreetMap，坐标应该是WGS84")
    print("4. OpenStreetMap使用WGS84坐标系，所以数据库应该使用WGS84")
    print("\n如果你的数据来源与OpenStreetMap不匹配，需要进行坐标转换")

def create_coordinate_fix_script():
    """创建坐标修正脚本"""
    script_content = '''
# 坐标修正SQL脚本（根据需要选择执行）

-- 如果数据库是GCJ-02，需要转换为WGS84（用于OpenStreetMap）
-- UPDATE scenic_area SET 
--     lat = (SELECT gcj02_to_wgs84(lat, lng) FROM scenic_area WHERE id = scenic_area.id),
--     lng = (SELECT gcj02_to_wgs84(lat, lng) FROM scenic_area WHERE id = scenic_area.id);

-- 如果数据库是BD-09，需要转换为WGS84（用于OpenStreetMap）  
-- UPDATE scenic_area SET
--     lat = (SELECT bd09_to_wgs84(lat, lng) FROM scenic_area WHERE id = scenic_area.id),
--     lng = (SELECT bd09_to_wgs84(lat, lng) FROM scenic_area WHERE id = scenic_area.id);
'''
    
    with open('coordinate_fix.sql', 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print("已创建坐标修正脚本: coordinate_fix.sql")

if __name__ == "__main__":
    check_coordinate_system()
    fix_coordinates_if_needed()
    create_coordinate_fix_script()
