"""
数据库初始化脚本
创建示例数据用于测试和演示
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from models.database import engine, get_db
from models.tables import Place, Edge, Food, User, Diary, ScenicArea
from core.auth import get_password_hash
import json
from datetime import datetime

def create_sample_data():
    """创建示例数据"""
    db = next(get_db())
    
    try:
        # 创建示例用户
        users = [
            User(
                username="admin",
                email="admin@tourism.com",
                password_hash=get_password_hash("admin123"),
                interests=["历史", "自然", "美食"]
            ),
            User(
                username="traveler1",
                email="traveler1@example.com",
                password_hash=get_password_hash("password123"),
                interests=["摄影", "文化", "建筑"]
            ),
            User(
                username="foodie",
                email="foodie@example.com",
                password_hash=get_password_hash("food123"),
                interests=["美食", "购物", "夜生活"]
            )
        ]
        
        for user in users:
            db.add(user)
        db.commit()
        print("创建示例用户")
        
        # 创建示例景区
        scenics = [
            ScenicArea(
                name="故宫博物院",
                category="历史文化",
                city="北京",
                lat=39.9163,
                lng=116.3972,
                heat=1000,
                rating=4.8,
                rating_count=5000,
                tags=["历史", "文化", "建筑", "世界遗产"],
                description="中国明清两代皇宫，世界最大古代宫殿建筑群"
            ),
            ScenicArea(
                name="天安门广场",
                category="历史文化",
                city="北京",
                lat=39.9055,
                lng=116.3976,
                heat=950,
                rating=4.7,
                rating_count=4500,
                tags=["历史", "文化", "广场"],
                description="世界上最大的城市广场之一"
            ),
            ScenicArea(
                name="颐和园",
                category="园林景观",
                city="北京",
                lat=39.9999,
                lng=116.2750,
                heat=850,
                rating=4.6,
                rating_count=3000,
                tags=["园林", "历史", "自然", "皇家园林"],
                description="清代皇家园林，世界文化遗产"
            ),
            ScenicArea(
                name="长城",
                category="历史文化",
                city="北京",
                lat=40.4319,
                lng=116.5704,
                heat=900,
                rating=4.9,
                rating_count=6000,
                tags=["历史", "建筑", "世界遗产", "军事"],
                description="世界七大奇迹之一，中国古代军事防御工程"
            ),
            ScenicArea(
                name="天坛公园",
                category="历史文化",
                city="北京",
                lat=39.8822,
                lng=116.4066,
                heat=750,
                rating=4.5,
                rating_count=2500,
                tags=["历史", "建筑", "宗教", "皇家"],
                description="明清两代皇帝祭天的场所，世界文化遗产"
            ),
        ]

        for scenic in scenics:
            db.add(scenic)
        db.commit()
        print("创建示例景区")

        # 创建示例内部地点（关联故宫，scenic_id=1）
        places = [
            Place(
                name="故宫东门售票处",
                type="facility",
                category="售票处",
                lat=39.9163,
                lng=116.3982,
                scenic_id=1,
                heat=100,
                rating=4.0,
                rating_count=500,
                tags=["售票", "服务"]
            ),
            Place(
                name="故宫停车场",
                type="facility",
                category="停车场",
                lat=39.9143,
                lng=116.3952,
                scenic_id=1,
                heat=200,
                rating=3.8,
                rating_count=300,
                tags=["停车", "交通"]
            ),
            Place(
                name="游客服务中心",
                type="facility",
                category="服务中心",
                lat=39.9173,
                lng=116.3962,
                scenic_id=1,
                heat=150,
                rating=4.2,
                rating_count=400,
                tags=["咨询", "服务", "休息"]
            ),
            Place(
                name="全聚德烤鸭店",
                type="building",
                category="餐厅",
                lat=39.9042,
                lng=116.4074,
                scenic_id=1,
                heat=600,
                rating=4.4,
                rating_count=2000,
                tags=["烤鸭", "北京菜", "老字号"]
            ),
            Place(
                name="海底捞火锅",
                type="building",
                category="餐厅",
                lat=39.9082,
                lng=116.3974,
                scenic_id=1,
                heat=500,
                rating=4.6,
                rating_count=1500,
                tags=["火锅", "川菜", "服务"]
            ),
        ]

        for place in places:
            db.add(place)
        db.commit()
        print("创建示例内部地点")
        
        # 创建道路连接（内部地点 place.id=1~5）
        edges = [
            Edge(from_id=1, to_id=2, distance=50, ideal_speed=1.2, congestion=0.8, road_type="walk"),
            Edge(from_id=1, to_id=3, distance=200, ideal_speed=1.2, congestion=0.7, road_type="walk"),
            Edge(from_id=2, to_id=3, distance=80, ideal_speed=1.2, congestion=0.6, road_type="walk"),
            Edge(from_id=3, to_id=4, distance=150, ideal_speed=1.2, congestion=0.5, road_type="walk"),
            Edge(from_id=4, to_id=5, distance=300, ideal_speed=1.4, congestion=0.8, road_type="walk"),
            Edge(from_id=1, to_id=5, distance=600, ideal_speed=1.4, congestion=0.7, road_type="walk"),
        ]
        
        for edge in edges:
            db.add(edge)
        db.commit()
        print("创建道路连接")
        
        # 创建美食数据（关联故宫景区，scenic_id=1）
        foods = [
            Food(
                name="北京烤鸭",
                scenic_id=1,
                cuisine="北京菜",
                price_range="$$$",
                rating=4.8,
                rating_count=1200,
                description="正宗北京烤鸭，皮脆肉嫩，配以薄饼、葱丝、甜面酱",
                tags=["烤鸭", "招牌菜", "必吃"]
            ),
            Food(
                name="涮羊肉",
                scenic_id=1,
                cuisine="北京菜",
                price_range="$$",
                rating=4.5,
                rating_count=800,
                description="传统涮羊肉，肉质鲜嫩，汤底鲜美",
                tags=["火锅", "羊肉", "传统"]
            ),
            Food(
                name="麻辣火锅",
                scenic_id=2,
                cuisine="川菜",
                price_range="$$",
                rating=4.7,
                rating_count=1500,
                description="正宗四川麻辣火锅，底料丰富，口感层次分明",
                tags=["火锅", "麻辣", "川菜"]
            ),
            Food(
                name="番茄锅",
                scenic_id=2,
                cuisine="火锅",
                price_range="$$",
                rating=4.4,
                rating_count=600,
                description="酸甜可口的番茄锅底，适合不吃辣的朋友",
                tags=["火锅", "番茄", "清淡"]
            ),
        ]
        
        for food in foods:
            db.add(food)
        db.commit()
        print("创建美食数据")
        
        # 创建示例日记
        diaries = [
            Diary(
                user_id=2,  # traveler1
                scenic_id=1,  # 故宫景区
                title="故宫一日游 - 穿越历史的震撼",
                content="""
                今天终于来到了梦寐以求的故宫！站在太和殿前，被这座宏伟的建筑深深震撼。
                
                早上8点就来到门口，虽然人很多，但是当踏入紫禁城的那一刻，所有的等待都值得了。
                红墙黄瓦，雕梁画栋，每一处细节都诉说着历史的沧桑。
                
                最让我印象深刻的是珍宝馆，那些精美的玉器和珠宝，展现了古代工匠的精湛技艺。
                在御花园里漫步，想象着古代皇帝和妃子们在这里的生活场景。
                
                建议大家早上早点来，避开人流高峰。记得穿舒服的鞋子，因为要走很多路。
                带上相机，这里的每一个角落都是绝美的风景！
                """,
                views=156,
                rating=4.6,
                media_urls=["https://example.com/photo1.jpg", "https://example.com/photo2.jpg"]
            ),
            Diary(
                user_id=3,  # foodie
                scenic_id=1,  # 故宫景区
                title="全聚德烤鸭初体验 - 不虚此行",
                content="""
                作为一名美食爱好者，来北京怎能错过正宗的全聚德烤鸭？
                
                店里的装修很有老北京的味道，服务员穿着传统服装，很有氛围感。
                烤鸭现片现上，师傅的刀工真是绝了，每一片都薄厚均匀。
                
                鸭皮金黄酥脆，蘸上白糖入口即化。鸭肉鲜嫩多汁，配上薄饼、葱丝、黄瓜条，
                再加上特制的甜面酱，简直是人间美味！
                
                除了烤鸭，这里的涮羊肉也很不错，肉质新鲜，汤底浓郁。
                价格虽然不便宜，但是绝对物有所值。强烈推荐给来北京的朋友们！
                """,
                views=89,
                rating=4.8,
                media_urls=["https://example.com/duck1.jpg", "https://example.com/duck2.jpg"]
            ),
            Diary(
                user_id=2,  # traveler1
                scenic_id=3,  # 颐和园景区
                title="颐和园 - 皇家园林的宁静之美",
                content="""
                颐和园真的是北京最美的园林之一！虽然占地面积很大，但是每一处都值得细细品味。
                
                昆明湖碧波荡漾，万寿山郁郁葱葱。走在长廊里，欣赏着梁上的彩绘，
                感受着皇家园林的精致与优雅。
                
                佛香阁是颐和园的标志性建筑，登高远眺，整个园林美景尽收眼底。
                十七孔桥横跨昆明湖，桥上的石狮子形态各异，栩栩如生。
                
                建议大家留出充足的时间，至少要半天才能逛完主要景点。
                春天来的时候，园里的花开得特别美，是拍照的好时节。
                """,
                views=124,
                rating=4.5,
                media_urls=["https://example.com/summer1.jpg"]
            )
        ]
        
        for diary in diaries:
            db.add(diary)
        db.commit()
        print("创建示例日记")
        
        print("\n示例数据创建完成！")
        print("\n用户账号：")
        print("- admin / admin123")
        print("- traveler1 / password123") 
        print("- foodie / food123")
        
    except Exception as e:
        print(f"创建示例数据失败: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("开始创建示例数据...")
    create_sample_data()
