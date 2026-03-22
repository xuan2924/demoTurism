"""
自动化数据填充脚本（Seed Data）
生成符合规格的模拟数据：
- 15个用户
- 220个地点节点（2个主要景区+建筑物+设施）
- ≥220条边（考虑距离、速度、拥挤度、多楼层）
- 每个景区15个美食条目和20篇日记
"""

import random
import math
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models.database import SessionLocal
from models.tables import User, Place, Edge, Diary, Food
from core.auth import get_password_hash
import logging

logger = logging.getLogger(__name__)

# 配置常量
USERS_COUNT = 15
PLACES_COUNT = 220
EDGES_COUNT = 220
SCENERIES = 2  # 主要景区数量
BUILDINGS_PER_SCENERY = 25  # 每个景区的建筑物
FACILITIES_PER_SCENERY = 55  # 每个景区的设施
DIARIES_PER_SCENERY = 20  # 每个景区的日记数
FOODS_PER_SCENERY = 15  # 每个景区的美食数

# 设施类别（涵盖10种以上）
FACILITY_CATEGORIES = [
    "洗手间", "咖啡馆", "商店", "餐厅", "信息亭", 
    "停车场", "出租站", "医务室", "办公室", "储物柜",
    "加油站", "自动售卖", "休息区", "充电站", "购票处"
]

# 建筑类别
BUILDING_CATEGORIES = [
    "教学楼", "宿舍楼", "图书馆", "科技馆", "景点建筑",
    "展览厅", "办公楼", "礼堂", "体育馆", "实验室",
    "食堂", "宿管楼", "保安室", "维修房", "仓库"
]

# 美食类型
CUISINES = [
    "中餐", "快餐", "咖啡", "甜品", "小吃",
    "海鲜", "烤肉", "素食", "火锅", "面食"
]

# 用户兴趣标签
INTERESTS_POOL = [
    "摄影", "美食", "历史", "自然", "建筑",
    "艺术", "运动", "娱乐", "购物", "休闲"
]

# 地点标签
PLACE_TAGS = [
    "必去", "热门", "文化", "自然", "现代",
    "经典", "休闲", "美食", "教育", "娱乐"
]

def generate_users(db: Session) -> list:
    """生成15个测试用户"""
    users = []
    usernames = [
        "alice", "bob", "charlie", "david", "emma",
        "frank", "grace", "henry", "iris", "jack",
        "kate", "liam", "mia", "noah", "olivia"
    ]
    
    for i, username in enumerate(usernames):
        user = User(
            username=username,
            password_hash=get_password_hash("pass123"),
            email=f"{username}@tourism.com",
            interests=random.sample(INTERESTS_POOL, k=random.randint(2, 5))
        )
        db.add(user)
        users.append(user)
    
    db.commit()
    logger.info(f"✓ 生成了 {len(users)} 个用户")
    return users

def generate_locations(db: Session) -> tuple:
    """
    生成220个地点：
    - 2个主要景区
    - 50个建筑物（每个景区25个）
    - 110个设施（每个景区55个）
    - 58个杂项节点（交叉口、停留点等）
    """
    places = []
    
    # 主要景区坐标
    scenic_coords = [
        {"name": "西湖景区", "lat": 30.25, "lng": 120.15},
        {"name": "浙大校园", "lat": 30.27, "lng": 120.10}
    ]
    
    scenic_places = []
    scenario_id_map = {}
    
    # 1. 创建主要景区
    for i, scenic in enumerate(scenic_coords):
        place = Place(
            name=scenic["name"],
            type="scenic",
            category="主景区",
            lat=scenic["lat"],
            lng=scenic["lng"],
            parent_id=None,
            tags=[PLACE_TAGS[i % len(PLACE_TAGS)], "必去"]
        )
        db.add(place)
        db.flush()  # 获取ID
        scenic_places.append(place)
        scenario_id_map[i] = place.id
    
    # 2. 创建建筑物（每个景区25个）
    building_places = []
    for scenario_idx, scenic_place in enumerate(scenic_places):
        base_lat = scenic_place.lat
        base_lng = scenic_place.lng
        
        for j in range(BUILDINGS_PER_SCENERY):
            # 在景区周围生成建筑物坐标
            offset_lat = random.uniform(-0.02, 0.02)
            offset_lng = random.uniform(-0.02, 0.02)
            
            # 多楼层支持：使用parent_id标识楼层关系
            building = Place(
                name=f"{scenic_place.name}-{random.choice(BUILDING_CATEGORIES)}{j}",
                type="building",
                category=random.choice(BUILDING_CATEGORIES),
                lat=base_lat + offset_lat,
                lng=base_lng + offset_lng,
                parent_id=scenic_place.id,
                tags=random.sample(PLACE_TAGS, k=random.randint(1, 3))
            )
            db.add(building)
            building_places.append(building)
    
    db.flush()
    
    # 3. 创建设施（每个景区55个）
    facility_places = []
    for scenario_idx, scenic_place in enumerate(scenic_places):
        base_lat = scenic_place.lat
        base_lng = scenic_place.lng
        
        for j in range(FACILITIES_PER_SCENERY):
            offset_lat = random.uniform(-0.025, 0.025)
            offset_lng = random.uniform(-0.025, 0.025)
            
            facility = Place(
                name=f"{scenic_place.name}-{random.choice(FACILITY_CATEGORIES)}{j}",
                type="facility",
                category=random.choice(FACILITY_CATEGORIES),
                lat=base_lat + offset_lat,
                lng=base_lng + offset_lng,
                parent_id=scenic_place.id,
                tags=random.sample(PLACE_TAGS, k=random.randint(1, 2))
            )
            db.add(facility)
            facility_places.append(facility)
    
    db.flush()
    
    # 4. 创建冗余/杂项位置（交叉口、连接点）
    junction_places = []
    for k in range(58):
        lat = random.uniform(30.24, 30.28)
        lng = random.uniform(120.08, 120.18)
        
        junction = Place(
            name=f"交叉口_{k}",
            type="junction",
            category="交叉口",
            lat=lat,
            lng=lng,
            parent_id=None,
            tags=["交通"]
        )
        db.add(junction)
        junction_places.append(junction)
    
    db.commit()
    
    places = scenic_places + building_places + facility_places + junction_places
    logger.info(f"✓ 生成了 {len(places)} 个地点")
    
    return places, scenic_places

def generate_edges(db: Session, places: list) -> int:
    """
    生成≥220条边：
    - 完整邻接关系（建筑物之间、设施之间）
    - 多楼层电梯模型（parent_id相同的地点之间）
    - 支持多种交通工具
    """
    edges = []
    
    # 工具参数表
    road_configs = {
        "walk": {"speed": 1.4, "congestion_range": (0.7, 1.0)},
        "bike": {"speed": 4.0, "congestion_range": (0.8, 1.0)},
        "cart": {"speed": 2.5, "congestion_range": (0.6, 0.95)}
    }
    
    def euclidean_distance(lat1, lng1, lat2, lng2):
        """计算两点间的欧几里得距离（米）"""
        # 简化：1度≈111km
        dlat = (lat2 - lat1) * 111000
        dlng = (lng2 - lng1) * 111000 * math.cos(math.radians(lat1))
        return math.sqrt(dlat**2 + dlng**2)
    
    # 1. 同景区内的连接（紧密网络）
    scenic_by_id = {}
    for place in places:
        if place.type == "scenic":
            scenic_by_id[place.id] = [p for p in places if p.parent_id == place.id]
    
    # 同一景区内的建筑/设施之间建立边
    for scenic_id, children in scenic_by_id.items():
        # 完全连接：每个节点与最近的3-5个节点连接
        for i, place1 in enumerate(children):
            neighbors = sorted(
                children,
                key=lambda p: euclidean_distance(place1.lat, place1.lng, p.lat, p.lng)
            )[1:5]  # 跳过自己，取最近的4个
            
            for place2 in neighbors:
                distance = euclidean_distance(place1.lat, place1.lng, place2.lat, place2.lng)
                
                # 这段边支持多种交通工具
                for vehicle, config in road_configs.items():
                    edge = Edge(
                        from_id=place1.id,
                        to_id=place2.id,
                        distance=distance,
                        ideal_speed=config["speed"],
                        congestion=random.uniform(*config["congestion_range"]),
                        road_type=vehicle
                    )
                    db.add(edge)
                    edges.append(edge)
                    
                    # 无向边：反向
                    edge_rev = Edge(
                        from_id=place2.id,
                        to_id=place1.id,
                        distance=distance,
                        ideal_speed=config["speed"],
                        congestion=random.uniform(*config["congestion_range"]),
                        road_type=vehicle
                    )
                    db.add(edge_rev)
                    edges.append(edge_rev)
    
    # 2. 多楼层电梯模型：同一parent_id的地点之间有电梯连接
    parent_children = {}
    for place in places:
        if place.parent_id:
            if place.parent_id not in parent_children:
                parent_children[place.parent_id] = []
            parent_children[place.parent_id].append(place)
    
    for parent_id, children in parent_children.items():
        # 每个建筑内的楼层之间通过电梯连接（距离很小）
        for place1 in children:
            for place2 in children:
                if place1.id < place2.id:  # 避免重复
                    # 电梯距离 = 垂直距离（简化为5米）
                    edge = Edge(
                        from_id=place1.id,
                        to_id=place2.id,
                        distance=5.0,
                        ideal_speed=0.5,  # 电梯速度较慢
                        congestion=0.8,
                        road_type="walk"  # 电梯使用标记为walk
                    )
                    db.add(edge)
                    edges.append(edge)
                    
                    # 反向
                    edge_rev = Edge(
                        from_id=place2.id,
                        to_id=place1.id,
                        distance=5.0,
                        ideal_speed=0.5,
                        congestion=0.8,
                        road_type="walk"
                    )
                    db.add(edge_rev)
                    edges.append(edge_rev)
    
    # 3. 景区间的连接（稀疏网络）
    scenic_places = [p for p in places if p.type == "scenic"]
    for i, scenic1 in enumerate(scenic_places):
        for scenic2 in scenic_places[i+1:]:
            distance = euclidean_distance(scenic1.lat, scenic1.lng, scenic2.lat, scenic2.lng)
            
            for vehicle, config in road_configs.items():
                edge = Edge(
                    from_id=scenic1.id,
                    to_id=scenic2.id,
                    distance=distance,
                    ideal_speed=config["speed"],
                    congestion=random.uniform(*config["congestion_range"]),
                    road_type=vehicle
                )
                db.add(edge)
                edges.append(edge)
                
                # 反向
                edge_rev = Edge(
                    from_id=scenic2.id,
                    to_id=scenic1.id,
                    distance=distance,
                    ideal_speed=config["speed"],
                    congestion=random.uniform(*config["congestion_range"]),
                    road_type=vehicle
                )
                db.add(edge_rev)
                edges.append(edge_rev)
    
    db.commit()
    logger.info(f"✓ 生成了 {len(edges)} 条边")
    
    return len(edges)

def generate_diaries(db: Session, users: list, scenic_places: list) -> int:
    """为每个景区生成20篇日记"""
    diaries = []
    diary_templates = [
        "今天游览了{place}，景色优美，令人印象深刻。",
        "在{place}度过了美好的一天，体验了当地的文化气息。",
        "{place}的夜景非常迷人，值得一来。",
        "非常喜欢{place}的建筑风格，拍了很多照片。",
        "与朋友一起游览{place}，留下了美好的回忆。",
    ]
    
    for scenic_place in scenic_places:
        for _ in range(DIARIES_PER_SCENERY):
            template = random.choice(diary_templates)
            content = template.format(place=scenic_place.name)
            
            # 添加更多内容
            content += f"\n\n今天天气很好，心情也很棒。在这个风景优美的地方，" \
                      f"我感受到了大自然的魅力。强烈推荐给所有热爱旅游的朋友们！"
            
            diary = Diary(
                user_id=random.choice(users).id,
                place_id=scenic_place.id,
                title=f"{scenic_place.name}游记 - {datetime.now().strftime('%Y%m%d')}",
                content=content,
                rating=random.uniform(3.5, 5.0),
                views=random.randint(10, 500),
                media_urls=[f"image_{i}.jpg" for i in range(random.randint(1, 5))],
                created_at=datetime.now() - timedelta(days=random.randint(1, 365))
            )
            db.add(diary)
            diaries.append(diary)
    
    db.commit()
    logger.info(f"✓ 生成了 {len(diaries)} 篇日记")
    
    return len(diaries)

def generate_foods(db: Session, scenic_places: list) -> int:
    """为每个景区生成15个美食条目"""
    foods = []
    food_templates = [
        "特色小吃",
        "传统美食",
        "地方特产",
        "著名餐厅",
        "街边小食"
    ]
    
    price_ranges = ["$", "$$", "$$$", "$$$$"]
    
    for scenic_place in scenic_places:
        for _ in range(FOODS_PER_SCENERY):
            food = Food(
                name=f"{scenic_place.name}-{random.choice(food_templates)}-{random.randint(1, 100)}",
                place_id=scenic_place.id,
                cuisine=random.choice(CUISINES),
                price_range=random.choice(price_ranges),
                rating=random.uniform(3.0, 5.0),
                rating_count=random.randint(5, 500),
                description=f"这是{scenic_place.name}的特色美食，值得品尝。",
                image_url=f"food_{random.randint(1, 100)}.jpg",
                tags=random.sample(PLACE_TAGS, k=random.randint(1, 3))
            )
            db.add(food)
            foods.append(food)
    
    db.commit()
    logger.info(f"✓ 生成了 {len(foods)} 个美食条目")
    
    return len(foods)

def seed_database():
    """执行完整的数据填充"""
    db = SessionLocal()
    
    try:
        logger.info("=" * 60)
        logger.info("开始填充数据库...")
        logger.info("=" * 60)
        
        # 检查数据库是否已有数据
        user_count = db.query(User).count()
        place_count = db.query(Place).count()
        
        if user_count > 0 or place_count > 0:
            logger.info(f"数据库已有数据 (用户: {user_count}, 地点: {place_count})")
            logger.info("跳过数据填充。如需重新填充，请先清空数据库。")
            return
        
        # 1. 生成用户
        users = generate_users(db)
        
        # 2. 生成地点
        places, scenic_places = generate_locations(db)
        
        # 3. 生成边
        edges_count = generate_edges(db, places)
        
        # 4. 生成日记
        diaries_count = generate_diaries(db, users, scenic_places)
        
        # 5. 生成美食
        foods_count = generate_foods(db, scenic_places)
        
        logger.info("=" * 60)
        logger.info("✓ 数据填充完成！")
        logger.info(f"  用户: {len(users)}")
        logger.info(f"  地点: {len(places)}")
        logger.info(f"  边: {edges_count}")
        logger.info(f"  日记: {diaries_count}")
        logger.info(f"  美食: {foods_count}")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"✗ 数据填充失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    
    seed_database()
