"""
数据库初始化脚本
创建示例数据用于测试和演示
"""

import sys
import os
_backend_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_backend_dir)
# Make imports stable regardless of current working directory:
# - keep backend-local imports like `from models...`
# - allow sibling top-level packages like `data_crawler...`
for _p in (_backend_dir, _project_root):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sqlalchemy.orm import Session
from models.database import engine, get_db
from models.tables import Place, Edge, Food, User, Diary, ScenicArea
from core.auth import get_password_hash
import json
from datetime import datetime
from data_crawler.final_import_to_db import import_scenic_area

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
                interests=["热门推荐", "人文历史"],
            ),
            User(
                username="traveler1",
                email="traveler1@example.com",
                password_hash=get_password_hash("password123"),
                interests=["拍照打卡", "亲子友好", "生活便利", "体育活动"],
            ),
            User(
                username="foodie",
                email="foodie@example.com",
                password_hash=get_password_hash("food123"),
                interests=["校园风光", "学术氛围", "拍照打卡"],
            ),
        ]

        # 检查用户是否已存在
        existing_users = []
        for user_data in users:
            existing_user = db.query(User).filter(
                (User.username == user_data.username) | 
                (User.email == user_data.email)
            ).first()
            if existing_user:
                print(f"用户 {user_data.username} ({user_data.email}) 已存在，跳过创建")
                existing_users.append(user_data)
        
        # 只创建不存在的用户
        new_users = [user for user in users if user not in existing_users]
        
        for user in new_users:
            db.add(user)
        if new_users:
            db.commit()
            print(f"创建 {len(new_users)} 个新用户")
        else:
            print("所有用户都已存在")

        print("开始导入景区数据...")
        import_scenic_area()
        print("景区数据导入完成")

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
                rating=4.6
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
                rating=4.8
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
                rating=4.5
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
