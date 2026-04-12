"""
数据库初始化脚本
创建示例数据用于测试和演示
"""

import sys
import os
from typing import TypedDict, List
_backend_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_backend_dir)
# Make imports stable regardless of current working directory:
# - keep backend-local imports like `from models...`
# - allow sibling top-level packages like `data_crawler...`
for _p in (_backend_dir, _project_root):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sqlalchemy.orm import Session
from sqlalchemy import create_engine, text
from models.database import engine, get_db
from models.tables import Place, Edge, Food, User, Diary, ScenicArea
from core.auth import get_password_hash, verify_password
import random
from datetime import datetime
from data_crawler.final_import_to_db import import_scenic_area


class UserSpec(TypedDict):
    """用户规格定义"""
    username: str
    email: str
    password: str
    interests: List[str]


SEED_USERS: List[UserSpec] = [
    {
        "username": "admin",
        "email": "admin@tourism.com",
        "password": "admin123",
        "interests": ["热门推荐", "人文历史"],
    },
    {
        "username": "traveler1",
        "email": "traveler1@example.com",
        "password": "password123",
        "interests": ["拍照打卡", "亲子友好", "生活便利", "体育活动"],
    },
    {
        "username": "foodie",
        "email": "foodie@example.com",
        "password": "food123",
        "interests": ["校园风光", "学术氛围", "拍照打卡"],
    },
    {
        "username": "hello",
        "email": "hello@example.com",
        "password": "hello123",
        "interests": ["人文历史", "亲子友好", "拍照打卡"],
    },
]


def ensure_seed_users(db) -> dict:
    """幂等创建示例用户，重复执行时复用并同步基础信息。"""
    created = 0
    updated = 0
    user_id_by_username: dict = {}

    for spec in SEED_USERS:
        username: str = spec["username"]
        email: str = spec["email"]
        password: str = spec["password"]
        interests: List[str] = spec["interests"]
        
        user = db.query(User).filter(User.username == username).first()
        if user is None:
            user = User(
                username=username,
                email=email,
                password_hash=get_password_hash(password),
                interests=interests,
            )
            db.add(user)
            db.flush()
            created += 1
        else:
            changed = False
            if user.email != email:
                user.email = email
                changed = True
            if user.interests != interests:
                user.interests = interests
                changed = True
            if not verify_password(password, user.password_hash):
                user.password_hash = get_password_hash(password)
                changed = True
            if changed:
                updated += 1

        user_id_by_username[username] = user.id

    db.commit()
    print(f"示例用户初始化完成（新增 {created}，更新 {updated}）")
    return user_id_by_username

def create_sample_data():
    """创建示例数据"""
    random.seed(0)  # 设置随机种子为0
    db = None

    try:
        # 首先导入景区数据（这会创建自己的数据库连接）
        print("开始导入景区数据...")
        import_scenic_area()
        print("景区数据导入完成")

        # 导入完成后，再获取一个新的数据库连接来处理其他数据
        db = next(get_db())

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

        # 获取用户ID映射，用于日记的user_id分配
        admin_user = db.query(User).filter(User.username == "admin").first()
        traveler1_user = db.query(User).filter(User.username == "traveler1").first()
        foodie_user = db.query(User).filter(User.username == "foodie").first()


        # 注意：景区数据和地点数据的 heat, rating, rating_count
        # 已由 import_scenic_area() 函数通过 fake_metrics 生成
        print("景区和地点数据的评分信息已由导入脚本初始化")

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

        # 创建示例日记（使用正确的用户ID映射）
        diaries = [
            Diary(
                user_id=traveler1_user.id,  # traveler1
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
                user_id=foodie_user.id,  # foodie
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
                user_id=traveler1_user.id,  # traveler1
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
            ),
            Diary(
                user_id=1,
                scenic_id=5,
                title="晨游古寺，心很静",
                content="""
                今天一早就进了景区，空气特别清新。
                沿着石阶慢慢走，听到钟声后整个人都安静下来。
                建筑保存得很好，细节很有历史感，适合慢慢看。
                """,
                views=212,
                rating=4.3
            ),
            Diary(
                user_id=2,
                scenic_id=8,
                title="湖边步道很适合散心",
                content="""
                下午在湖边走了一圈，风不大，体感非常舒服。
                步道两侧绿化很好，随手拍都很出片。
                如果时间够，建议绕湖完整走一圈，体验更好。
                """,
                views=305,
                rating=4.4
            ),
            Diary(
                user_id=3,
                scenic_id=12,
                title="夜景灯光真的惊喜",
                content="""
                原本只是路过，结果被夜景灯光吸引住了。
                水面倒影和古建筑搭配起来很有氛围感。
                晚上人不算多，拍照体验比白天更轻松。
                """,
                views=178,
                rating=4.6
            ),
            Diary(
                user_id=1,
                scenic_id=16,
                title="亲子路线安排刚刚好",
                content="""
                带小朋友来玩，路线不累，配套设施也比较全。
                中途有休息区和小吃点，整体节奏很好掌控。
                孩子最喜欢互动展区，停留了很久。
                """,
                views=267,
                rating=4.5
            ),
            Diary(
                user_id=2,
                scenic_id=21,
                title="老街慢逛半天不腻",
                content="""
                这条老街比想象中更有味道，店铺风格很统一。
                有不少本地小吃，价格也比较友好。
                建议避开正午，傍晚时分氛围最好。
                """,
                views=194,
                rating=4.2
            ),
            Diary(
                user_id=3,
                scenic_id=27,
                title="博物馆内容很扎实",
                content="""
                展陈逻辑清晰，从起源到发展讲得很完整。
                讲解员非常专业，很多细节都讲得生动。
                喜欢历史文化的朋友应该会很满足。
                """,
                views=356,
                rating=4.7
            ),
            Diary(
                user_id=1,
                scenic_id=33,
                title="山道有点累但很值",
                content="""
                上山路段坡度不小，建议穿防滑鞋。
                到观景台后视野开阔，远处层次感很强。
                休息后再下山会轻松很多，整体体验很棒。
                """,
                views=143,
                rating=4.4
            ),
            Diary(
                user_id=2,
                scenic_id=39,
                title="雨天来反而更有感觉",
                content="""
                今天小雨，石板路和青瓦都显得更有质感。
                游客比平时少，拍照更容易取景。
                记得带伞和防水鞋，体验会更从容。
                """,
                views=121,
                rating=4.1
            ),
            Diary(
                user_id=3,
                scenic_id=44,
                title="美食集市太好逛了",
                content="""
                景区外的美食集市选择很多，几乎没有踩雷。
                本地特色小吃都能尝到，分量也实在。
                建议空着肚子来，一次吃个过瘾。
                """,
                views=402,
                rating=4.8
            ),
            Diary(
                user_id=1,
                scenic_id=52,
                title="清晨拍照黄金时段",
                content="""
                早上七点入园，光线柔和、人也少。
                主景点几乎不用排队，出片效率很高。
                喜欢拍照的话一定要早起，真的值得。
                """,
                views=233,
                rating=4.6
            ),
            Diary(
                user_id=2,
                scenic_id=61,
                title="文化演出很有诚意",
                content="""
                临时买票看了演出，舞台效果比预期好很多。
                编排紧凑，地方文化元素融入得自然。
                全程节奏在线，看完很有记忆点。
                """,
                views=289,
                rating=4.7
            ),
            Diary(
                user_id=3,
                scenic_id=68,
                title="古桥和河道非常出片",
                content="""
                这片区域建筑和水系保留得很好。
                站在古桥中段拍两岸，构图非常舒服。
                傍晚蓝调时刻最美，建议多留一会儿。
                """,
                views=198,
                rating=4.5
            ),
            Diary(
                user_id=1,
                scenic_id=74,
                title="一步一景，适合慢游",
                content="""
                不需要赶行程，边走边看反而更有收获。
                每个小院落都有不同主题，细节很耐看。
                喜欢安静旅行的人会很喜欢这里。
                """,
                views=165,
                rating=4.3
            ),
            Diary(
                user_id=2,
                scenic_id=81,
                title="观景平台风景绝了",
                content="""
                坐缆车上去后步行十分钟到平台。
                远山、湖面和城市天际线同框，非常震撼。
                风比较大，建议带件外套防风。
                """,
                views=344,
                rating=4.8
            ),
            Diary(
                user_id=3,
                scenic_id=89,
                title="小众景点意外惊艳",
                content="""
                朋友推荐来的，人不多但维护得很好。
                展示内容不花哨，反而更有真实感。
                如果不喜欢拥挤，这里是不错选择。
                """,
                views=137,
                rating=4.2
            ),
            Diary(
                user_id=1,
                scenic_id=97,
                title="沿江骑行体验很棒",
                content="""
                租了自行车沿江骑行，路况整体平稳。
                补给点分布合理，不用担心中途断水。
                傍晚逆风稍大，建议提前规划返程时间。
                """,
                views=276,
                rating=4.4
            ),
            Diary(
                user_id=2,
                scenic_id=104,
                title="花海区域太治愈了",
                content="""
                一进园区就闻到花香，色彩层次特别丰富。
                拍人像很出效果，背景干净又明亮。
                工作日人少，体验明显更舒服。
                """,
                views=318,
                rating=4.7
            ),
            Diary(
                user_id=3,
                scenic_id=112,
                title="旧城墙段落保留完整",
                content="""
                这一段城墙可以近距离看到砖石纹理。
                旁边有简要介绍牌，阅读门槛不高。
                历史感很强，适合慢慢走慢慢看。
                """,
                views=159,
                rating=4.3
            ),
            Diary(
                user_id=1,
                scenic_id=119,
                title="本地导览值得一听",
                content="""
                报了一个一小时导览，信息密度很高。
                讲解会结合真实故事，听起来不枯燥。
                对第一次来的人特别友好，推荐体验。
                """,
                views=241,
                rating=4.6
            ),
            Diary(
                user_id=2,
                scenic_id=127,
                title="石窟细节令人震撼",
                content="""
                现场看比图片震撼太多，雕刻层次丰富。
                灯光控制得好，细节也能看得很清楚。
                建议跟着推荐路线走，不容易遗漏重点。
                """,
                views=387,
                rating=4.9
            ),
            Diary(
                user_id=3,
                scenic_id=135,
                title="滨水公园适合发呆",
                content="""
                今天主要就是放空，沿着水边坐了很久。
                草坪维护不错，很多人带野餐垫来休息。
                不赶景点的话，这里会让人很放松。
                """,
                views=173,
                rating=4.2
            ),
            Diary(
                user_id=1,
                scenic_id=143,
                title="古镇夜游氛围拉满",
                content="""
                晚上灯笼点亮后整条街都很有感觉。
                小桥流水和木质建筑在夜色里特别温柔。
                走走停停两个小时，完全不会觉得无聊。
                """,
                views=329,
                rating=4.8
            ),
            Diary(
                user_id=2,
                scenic_id=151,
                title="登塔看城景很开阔",
                content="""
                塔内楼梯不算陡，体力一般也能接受。
                到顶层后视角很广，城市肌理一览无余。
                天气晴朗时来，观景效果会更好。
                """,
                views=221,
                rating=4.5
            ),
            Diary(
                user_id=3,
                scenic_id=160,
                title="主题展策展在线",
                content="""
                整体动线设计合理，信息阅读很顺畅。
                互动装置不多但质量高，体验感不错。
                周边文创也有亮点，值得逛一圈。
                """,
                views=186,
                rating=4.4
            ),
            Diary(
                user_id=1,
                scenic_id=169,
                title="徒步线路难度友好",
                content="""
                全程大概两小时，坡度变化比较平缓。
                路标清晰，岔路口都有提示，不易迷路。
                中段有观景点，休息拍照都很方便。
                """,
                views=258,
                rating=4.3
            ),
            Diary(
                user_id=2,
                scenic_id=177,
                title="老码头故事感很强",
                content="""
                沿着木栈道走，能感受到旧时商贸气息。
                一些老建筑改造成展馆，利用得很巧妙。
                整体不商业化过度，体验比较舒适。
                """,
                views=147,
                rating=4.1
            ),
            Diary(
                user_id=3,
                scenic_id=186,
                title="亲水平台夕阳太美",
                content="""
                赶在日落前到达，天空颜色变化非常丰富。
                水面反光很好看，随手拍都很有氛围。
                建议提前占个好位置，夕阳时间很短。
                """,
                views=312,
                rating=4.7
            ),
            Diary(
                user_id=1,
                scenic_id=195,
                title="古村落生活气息浓",
                content="""
                村里仍有居民生活，不是纯展示型景区。
                街巷干净整洁，老屋修缮也比较克制。
                走在里面会有种慢下来的感觉。
                """,
                views=168,
                rating=4.4
            ),
            Diary(
                user_id=2,
                scenic_id=204,
                title="湿地观鸟超出预期",
                content="""
                观景台位置安排合理，视野比较开阔。
                志愿者会提醒观鸟礼仪，体验很专业。
                带长焦会更好拍，不带也能看得尽兴。
                """,
                views=283,
                rating=4.6
            ),
            Diary(
                user_id=3,
                scenic_id=214,
                title="旧厂区改造很有设计感",
                content="""
                保留了原有工业结构，又加入现代展陈。
                空间开阔，光影变化非常有层次。
                适合看展也适合拍照，一地两用。
                """,
                views=239,
                rating=4.5
            ),
            Diary(
                user_id=1,
                scenic_id=223,
                title="周末短途放松首选",
                content="""
                从市区过来交通方便，不需要复杂规划。
                景点分布集中，一天内能轻松逛完。
                整体节奏轻松，适合周末临时起意出行。
                """,
                views=201,
                rating=4.3
            ),
            Diary(
                user_id=2,
                scenic_id=231,
                title="压轴一站，完美收官",
                content="""
                把这站放在行程最后，体验感非常完整。
                风景、文化和餐饮都比较均衡，没有短板。
                整体服务在线，是会想二刷的地方。
                """,
                views=364,
                rating=4.8
            )
        ]

        # 创建用户ID映射，用于修复日记中的user_id
        user_id_map = {
            1: admin_user.id if admin_user else None,
            2: traveler1_user.id if traveler1_user else None,
            3: foodie_user.id if foodie_user else None,
        }
        
        for diary in diaries:
            # 使用映射表替换user_id
            if diary.user_id in user_id_map and user_id_map[diary.user_id]:
                diary.user_id = user_id_map[diary.user_id]
            # Some existing DB schemas define updated_at as NOT NULL without default.
            if diary.updated_at is None:
                diary.updated_at = datetime.now()
            db.add(diary)
        db.commit()
        print("创建示例日记")

        print("\n示例数据创建完成！")
        print("\n用户账号：")
        print("- admin / admin123")
        print("- traveler1 / password123") 
        print("- foodie / food123")
        print("- hello / hello123")

    except Exception as e:
        print(f"创建示例数据失败: {e}")
        if db:
            db.rollback()
    finally:
        if db:
            db.close()

if __name__ == "__main__":
    print("开始创建示例数据...")
    create_sample_data()
