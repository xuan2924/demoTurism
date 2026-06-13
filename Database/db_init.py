import asyncio
import csv
import json
import random
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from passlib.context import CryptContext
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from Backend.utils.huffman import encode_text_to_binary

BASE_DIR = Path(__file__).resolve().parent
SCHEMA_SQL_PATH = BASE_DIR / "schema.sql"
ID2NAME_CSV_PATH = BASE_DIR / "id2name.csv"

DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = "123456"
DB_NAME = "trip"
DB_CHARSET = "utf8mb4"

CREATE_TABLE_NAME_RE = re.compile(
    r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`([^`]+)`",
    re.IGNORECASE,
)
CREATE_TRIGGER_NAME_RE = re.compile(
    r"CREATE\s+TRIGGER\s+`([^`]+)`",
    re.IGNORECASE,
)
AUTO_INCREMENT_ID_TABLES = ("User", "TravelNote", "TravelNoteLike", "TravelNoteRating", "SpotReview", "Token")


TAGS_CANDIDATES = [
    "自然风光",
    "人文历史",
    "城市漫游",
    "休闲放松",
    "亲子出游",
    "美食探店",
    "购物逛街",
    "运动健身",
    "观光打卡",
    "摄影出片",
    "学习参观",
    "娱乐体验",
    "社交聚会",
    "深度探索",
    "轻松随行",
]
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
BASE_TEST_USERS = [
    {
        "id": 1,
        "phone": "13800138000",
        "password": "test123456",
        "nickname": "旅行测试一号",
        "tag": ["自然风光", "摄影出片"],
        "visited_spots": [23, 169],
    },
    {
        "id": 2,
        "phone": "13900139000",
        "password": "test234567",
        "nickname": "旅行测试二号",
        "tag": ["美食探店", "城市漫游"],
        "visited_spots": [1, 12, 45],
    },
    {
        "id": 3,
        "phone": "13700137000",
        "password": "test345678",
        "nickname": "旅行测试三号",
        "tag": ["学习参观", "深度探索"],
        "visited_spots": [],
    },
]


EXTRA_TEST_USERS = [
    {"id": 4, "phone": "13610000004", "password": "seedpass04", "nickname": "旅行扩展用户04", "tag": ["自然风光", "美食探店"], "visited_spots": [3, 5]},
    {"id": 5, "phone": "13610000005", "password": "seedpass05", "nickname": "旅行扩展用户05", "tag": ["人文历史", "购物逛街"], "visited_spots": [6, 7]},
    {"id": 6, "phone": "13610000006", "password": "seedpass06", "nickname": "旅行扩展用户06", "tag": ["城市漫游", "运动健身"], "visited_spots": [15, 30]},
    {"id": 7, "phone": "13610000007", "password": "seedpass07", "nickname": "旅行扩展用户07", "tag": ["休闲放松", "观光打卡"], "visited_spots": [32, 33]},
    {"id": 8, "phone": "13610000008", "password": "seedpass08", "nickname": "旅行扩展用户08", "tag": ["亲子出游", "摄影出片"], "visited_spots": [38, 3]},
    {"id": 9, "phone": "13610000009", "password": "seedpass09", "nickname": "旅行扩展用户09", "tag": ["美食探店", "学习参观"], "visited_spots": [5, 6]},
    {"id": 10, "phone": "13610000010", "password": "seedpass10", "nickname": "旅行扩展用户10", "tag": ["购物逛街", "娱乐体验"], "visited_spots": [7, 15]},
    {"id": 11, "phone": "13610000011", "password": "seedpass11", "nickname": "旅行扩展用户11", "tag": ["运动健身", "社交聚会"], "visited_spots": [30, 32]},
    {"id": 12, "phone": "13610000012", "password": "seedpass12", "nickname": "旅行扩展用户12", "tag": ["观光打卡", "深度探索"], "visited_spots": [33, 38]},
    {"id": 13, "phone": "13610000013", "password": "seedpass13", "nickname": "旅行扩展用户13", "tag": ["摄影出片", "轻松随行"], "visited_spots": [3, 15]},
]


TEST_USERS = BASE_TEST_USERS + EXTRA_TEST_USERS

SEED_TOKENS = [
    {
        "id": 4001,
        "user_id": 1,
        "token": "seed-token-user-1-active",
        "expired_at": "2027-05-01 08:00:00",
        "revoked_at": None,
        "created_at": "2026-05-01 08:00:00",
    },
    {
        "id": 4002,
        "user_id": 2,
        "token": "seed-token-user-2-active",
        "expired_at": "2027-05-02 09:30:00",
        "revoked_at": None,
        "created_at": "2026-05-02 09:30:00",
    },
    {
        "id": 4003,
        "user_id": 3,
        "token": "seed-token-user-3-revoked",
        "expired_at": "2026-12-31 23:59:59",
        "revoked_at": "2026-05-05 21:00:00",
        "created_at": "2026-05-03 21:00:00",
    },
]

SEED_TRAVEL_NOTE_LIKES = [
    {
        "id": 5001,
        "travel_note_id": 1001,
        "user_id": 2,
        "created_at": "2026-05-01 20:00:00",
    },
    {
        "id": 5002,
        "travel_note_id": 1001,
        "user_id": 3,
        "created_at": "2026-05-02 08:00:00",
    },
    {
        "id": 5003,
        "travel_note_id": 1002,
        "user_id": 1,
        "created_at": "2026-05-02 21:00:00",
    },
    {
        "id": 5004,
        "travel_note_id": 1003,
        "user_id": 1,
        "created_at": "2026-05-03 21:00:00",
    },
    {
        "id": 5005,
        "travel_note_id": 1003,
        "user_id": 2,
        "created_at": "2026-05-03 22:00:00",
    },
    {
        "id": 5006,
        "travel_note_id": 1004,
        "user_id": 2,
        "created_at": "2026-05-04 18:00:00",
    },
    {
        "id": 5007,
        "travel_note_id": 1005,
        "user_id": 3,
        "created_at": "2026-05-04 20:30:00",
    },
    {
        "id": 5008,
        "travel_note_id": 1006,
        "user_id": 1,
        "created_at": "2026-05-05 19:10:00",
    },
]

EXTRA_SEED_TRAVEL_NOTE_LIKES = [
    {"id": 6001, "travel_note_id": 1101, "user_id": 2, "created_at": "2026-05-06 09:20:00"},
    {"id": 6002, "travel_note_id": 1102, "user_id": 3, "created_at": "2026-05-06 11:20:00"},
    {"id": 6003, "travel_note_id": 1103, "user_id": 4, "created_at": "2026-05-06 13:20:00"},
    {"id": 6004, "travel_note_id": 1104, "user_id": 5, "created_at": "2026-05-06 15:20:00"},
    {"id": 6005, "travel_note_id": 1105, "user_id": 6, "created_at": "2026-05-06 17:20:00"},
    {"id": 6006, "travel_note_id": 1106, "user_id": 7, "created_at": "2026-05-06 19:20:00"},
    {"id": 6007, "travel_note_id": 1107, "user_id": 8, "created_at": "2026-05-06 21:20:00"},
    {"id": 6008, "travel_note_id": 1108, "user_id": 9, "created_at": "2026-05-06 23:20:00"},
    {"id": 6009, "travel_note_id": 1109, "user_id": 10, "created_at": "2026-05-07 01:20:00"},
    {"id": 6010, "travel_note_id": 1110, "user_id": 11, "created_at": "2026-05-07 03:20:00"},
    {"id": 6011, "travel_note_id": 1111, "user_id": 12, "created_at": "2026-05-07 05:20:00"},
    {"id": 6012, "travel_note_id": 1112, "user_id": 13, "created_at": "2026-05-07 07:20:00"},
    {"id": 6013, "travel_note_id": 1113, "user_id": 1, "created_at": "2026-05-07 09:20:00"},
    {"id": 6014, "travel_note_id": 1114, "user_id": 2, "created_at": "2026-05-07 11:20:00"},
    {"id": 6015, "travel_note_id": 1115, "user_id": 3, "created_at": "2026-05-07 13:20:00"},
    {"id": 6016, "travel_note_id": 1116, "user_id": 4, "created_at": "2026-05-07 15:20:00"},
    {"id": 6017, "travel_note_id": 1117, "user_id": 5, "created_at": "2026-05-07 17:20:00"},
    {"id": 6018, "travel_note_id": 1118, "user_id": 6, "created_at": "2026-05-07 19:20:00"},
    {"id": 6019, "travel_note_id": 1119, "user_id": 7, "created_at": "2026-05-07 21:20:00"},
    {"id": 6020, "travel_note_id": 1120, "user_id": 8, "created_at": "2026-05-07 23:20:00"},
    {"id": 6021, "travel_note_id": 1121, "user_id": 9, "created_at": "2026-05-08 01:20:00"},
    {"id": 6022, "travel_note_id": 1122, "user_id": 10, "created_at": "2026-05-08 03:20:00"},
    {"id": 6023, "travel_note_id": 1123, "user_id": 11, "created_at": "2026-05-08 05:20:00"},
    {"id": 6024, "travel_note_id": 1124, "user_id": 12, "created_at": "2026-05-08 07:20:00"},
    {"id": 6025, "travel_note_id": 1125, "user_id": 13, "created_at": "2026-05-08 09:20:00"},
    {"id": 6026, "travel_note_id": 1126, "user_id": 1, "created_at": "2026-05-08 11:20:00"},
    {"id": 6027, "travel_note_id": 1127, "user_id": 2, "created_at": "2026-05-08 13:20:00"},
    {"id": 6028, "travel_note_id": 1128, "user_id": 3, "created_at": "2026-05-08 15:20:00"},
    {"id": 6029, "travel_note_id": 1129, "user_id": 4, "created_at": "2026-05-08 17:20:00"},
    {"id": 6030, "travel_note_id": 1130, "user_id": 5, "created_at": "2026-05-08 19:20:00"},
    {"id": 6031, "travel_note_id": 1131, "user_id": 6, "created_at": "2026-05-08 21:20:00"},
    {"id": 6032, "travel_note_id": 1132, "user_id": 7, "created_at": "2026-05-08 23:20:00"},
    {"id": 6033, "travel_note_id": 1133, "user_id": 8, "created_at": "2026-05-09 01:20:00"},
    {"id": 6034, "travel_note_id": 1134, "user_id": 9, "created_at": "2026-05-09 03:20:00"},
    {"id": 6035, "travel_note_id": 1135, "user_id": 10, "created_at": "2026-05-09 05:20:00"},
    {"id": 6036, "travel_note_id": 1136, "user_id": 11, "created_at": "2026-05-09 07:20:00"},
    {"id": 6037, "travel_note_id": 1137, "user_id": 12, "created_at": "2026-05-09 09:20:00"},
    {"id": 6038, "travel_note_id": 1138, "user_id": 13, "created_at": "2026-05-09 11:20:00"},
    {"id": 6039, "travel_note_id": 1139, "user_id": 1, "created_at": "2026-05-09 13:20:00"},
    {"id": 6040, "travel_note_id": 1140, "user_id": 2, "created_at": "2026-05-09 15:20:00"},
]

SEED_TRAVEL_NOTE_LIKES += EXTRA_SEED_TRAVEL_NOTE_LIKES

EXTRA_BASE_TRAVEL_NOTE_LIKES = [
    {"id": 6041, "travel_note_id": 1001, "user_id": 4, "created_at": "2026-05-02 09:00:00"},
    {"id": 6042, "travel_note_id": 1001, "user_id": 5, "created_at": "2026-05-02 10:00:00"},
    {"id": 6043, "travel_note_id": 1001, "user_id": 6, "created_at": "2026-05-02 11:00:00"},
    {"id": 6044, "travel_note_id": 1001, "user_id": 7, "created_at": "2026-05-02 12:00:00"},
    {"id": 6045, "travel_note_id": 1002, "user_id": 3, "created_at": "2026-05-03 09:00:00"},
    {"id": 6046, "travel_note_id": 1002, "user_id": 4, "created_at": "2026-05-03 10:00:00"},
    {"id": 6047, "travel_note_id": 1002, "user_id": 5, "created_at": "2026-05-03 11:00:00"},
    {"id": 6048, "travel_note_id": 1002, "user_id": 6, "created_at": "2026-05-03 12:00:00"},
    {"id": 6049, "travel_note_id": 1003, "user_id": 4, "created_at": "2026-05-04 09:00:00"},
    {"id": 6050, "travel_note_id": 1003, "user_id": 5, "created_at": "2026-05-04 10:00:00"},
    {"id": 6051, "travel_note_id": 1003, "user_id": 6, "created_at": "2026-05-04 11:00:00"},
    {"id": 6052, "travel_note_id": 1003, "user_id": 7, "created_at": "2026-05-04 12:00:00"},
    {"id": 6053, "travel_note_id": 1004, "user_id": 3, "created_at": "2026-05-05 09:00:00"},
    {"id": 6054, "travel_note_id": 1004, "user_id": 4, "created_at": "2026-05-05 10:00:00"},
    {"id": 6055, "travel_note_id": 1004, "user_id": 5, "created_at": "2026-05-05 11:00:00"},
    {"id": 6056, "travel_note_id": 1005, "user_id": 1, "created_at": "2026-05-05 12:30:00"},
    {"id": 6057, "travel_note_id": 1005, "user_id": 4, "created_at": "2026-05-05 13:30:00"},
    {"id": 6058, "travel_note_id": 1005, "user_id": 5, "created_at": "2026-05-05 14:30:00"},
    {"id": 6059, "travel_note_id": 1006, "user_id": 2, "created_at": "2026-05-05 15:30:00"},
    {"id": 6060, "travel_note_id": 1006, "user_id": 4, "created_at": "2026-05-05 16:30:00"},
    {"id": 6061, "travel_note_id": 1006, "user_id": 5, "created_at": "2026-05-05 17:30:00"},
    {"id": 6062, "travel_note_id": 1006, "user_id": 6, "created_at": "2026-05-05 18:30:00"},
]

SEED_TRAVEL_NOTE_LIKES += EXTRA_BASE_TRAVEL_NOTE_LIKES

SEED_TRAVEL_NOTES = [
    {
        "id": 1001,
        "user_id": 1,
        "title": "北京中轴线暴走一日",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
        "intro": "这次把行程压缩到一天，从故宫一路走到天坛，再把傍晚留给长城，节奏很满，但每一站都值回票价。",
        "outro": "如果只给外地朋友推荐一条北京经典线路，我还是会选这条线，历史感、仪式感和城市尺度都很完整。",
        "outro_video": "/comment-video/1.mp4",
        "rating_avg": 4.7,
        "rating_count": 15,
        "view_count": 256,
        "created_at": "2026-05-01 09:00:00",
        "reviews": [
            {
                "id": 2001,
                "spot_id": 3,
                "score": 5,
                "content": "故宫适合一开门就进，早上的光线很干净，中轴线一路拍过去层次特别稳，建议提前规划想看的宫殿，不然很容易走散。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
                ],
                "display_order": 1,
                "created_at": "2026-05-01 10:30:00",
                "updated_at": "2026-05-01 10:30:00",
            },
            {
                "id": 2002,
                "spot_id": 6,
                "score": 5,
                "content": "天坛最出片的是祈年殿周边的大空间，建筑比例非常舒服，绕着回音壁慢慢走，反而能感受到它的安静。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
                ],
                "display_order": 2,
                "created_at": "2026-05-01 13:40:00",
                "updated_at": "2026-05-01 13:40:00",
            },
            {
                "id": 2003,
                "spot_id": 7,
                "score": 4,
                "content": "八达岭商业化最重，但交通也最省心。下午去风大一点，山脊线很开阔，第一次来北京还是值得打卡。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
                ],
                "display_order": 3,
                "created_at": "2026-05-01 18:10:00",
                "updated_at": "2026-05-01 18:10:00",
            },
        ],
    },
    {
        "id": 1002,
        "user_id": 2,
        "title": "杭州慢游：把西湖留到傍晚",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
        "intro": "杭州这趟没有排满清单，只留了两个核心点位。白天在湖边慢慢绕，晚上再看灯光和水面的颜色变化，反而更轻松。",
        "outro": "西湖不是靠景点密度取胜，而是靠步行和停留。愿意放慢一点，体验会比赶场更好。",
        "rating_avg": 4.5,
        "rating_count": 12,
        "view_count": 189,
        "created_at": "2026-05-02 16:00:00",
        "reviews": [
            {
                "id": 2004,
                "spot_id": 30,
                "score": 5,
                "content": "西湖真正舒服的时段是傍晚，湖风起来以后体感很好，站在湖边看雷峰塔和山线一起亮起来，会觉得这座城市节奏很松。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_-_Hangzhou%2C_China.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-02 18:20:00",
                "updated_at": "2026-05-02 18:20:00",
            },
            {
                "id": 2005,
                "spot_id": 32,
                "score": 4,
                "content": "雷峰塔更适合和西湖放在同一段时间里体验，白天看塔身线条，傍晚看倒影和湖面颜色变化，节奏会比单独登塔更完整。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
                ],
                "display_order": 2,
                "created_at": "2026-05-02 20:00:00",
                "updated_at": "2026-05-02 20:00:00",
            },
        ],
    },
    {
        "id": 1003,
        "user_id": 3,
        "title": "江南小镇的一天留给乌镇",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Wuzhen%2C_Watertown.jpg",
        "intro": "这一趟只安排了乌镇，没有硬塞周边景点。白天看水巷，夜里看灯和倒影，时间拉长以后，古镇的层次才会出来。",
        "outro": "乌镇适合住一晚，不然很难避开人潮。真正让我记住的不是某个机位，而是晚上的河面和慢下来的脚步。",
        "rating_avg": 4.8,
        "rating_count": 8,
        "view_count": 142,
        "created_at": "2026-05-03 11:00:00",
        "reviews": [
            {
                "id": 2006,
                "spot_id": 33,
                "score": 5,
                "content": "乌镇最好的体验在清晨和夜里，白天人流多的时候更适合找一家临河的店坐着，看船和光影变化。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Wuzhen%2C_Watertown.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-03 12:30:00",
                "updated_at": "2026-05-03 12:30:00",
            },
        ],
    },
    {
        "id": 1004,
        "user_id": 1,
        "title": "北京园林半日慢逛",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Beijing%2C_Summer_Palace_%286170361562%29.jpg",
        "intro": "这一段行程没有安排太多点位，只留给颐和园。湖面、长廊和远处山线把节奏自然放慢，比打卡式赶路舒服很多。",
        "outro": "北京并不只有宏大的历史轴线，像颐和园这种需要停下来看的地方，反而更容易让人记住。",
        "rating_avg": 4.6,
        "rating_count": 10,
        "view_count": 178,
        "created_at": "2026-05-04 09:20:00",
        "reviews": [
            {
                "id": 2007,
                "spot_id": 5,
                "score": 5,
                "content": "颐和园适合留出完整半天，昆明湖边的视野非常开阔，沿湖慢走时每隔一段都会出现新的取景框，拍照和放空都很合适。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Beijing%2C_Summer_Palace_%286170361562%29.jpg",
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Summer_Palace%2C_Beijing.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-04 11:10:00",
                "updated_at": "2026-05-04 11:10:00",
            }
        ],
    },
    {
        "id": 1005,
        "user_id": 2,
        "title": "苏州园林只看拙政园",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/The_Humble_Administrator%27s_Garden%2C_Suzhou%2C_China_%2837825378061%29.jpg",
        "intro": "苏州这次只挑了一个园林细看。与其追着几个点位赶，不如在园子里多绕几圈，才能看出借景和水面组织的妙处。",
        "outro": "拙政园最值得的不是某一张照片，而是走动过程中景框不断变化的节奏，这种层层展开的体验很难被压缩。",
        "rating_avg": 4.9,
        "rating_count": 6,
        "view_count": 95,
        "created_at": "2026-05-04 14:00:00",
        "reviews": [
            {
                "id": 2008,
                "spot_id": 38,
                "score": 5,
                "content": "拙政园里每个转角的景深都做得很细，亭、桥、水面和植物之间的比例非常耐看，建议放慢速度，不要只走主游线。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/The_Humble_Administrator%27s_Garden%2C_Suzhou%2C_China_%2837825378061%29.jpg",
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Humble_Administrator%27s_Garden.JPG",
                ],
                "display_order": 1,
                "created_at": "2026-05-04 16:20:00",
                "updated_at": "2026-05-04 16:20:00",
            }
        ],
    },
    {
        "id": 1006,
        "user_id": 3,
        "title": "西安老城从塔下走回城里",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Wild_Goose_Pagoda.jpg",
        "intro": "西安这次没有做复杂线路，只围绕一条最经典的城市体验展开：先看大雁塔，再回到城墙附近，把白天和夜色都留给老城。",
        "outro": "这类城市最适合步行串联，真正让体验完整的不是景点数量，而是从塔下到城墙的空间变化。",
        "rating_avg": 4.4,
        "rating_count": 9,
        "view_count": 134,
        "created_at": "2026-05-05 10:30:00",
        "reviews": [
            {
                "id": 2009,
                "spot_id": 15,
                "score": 5,
                "content": "大雁塔的辨识度非常高，远看比例挺拔，近看砖石层次也很扎实。建议傍晚去，广场灯光和塔身一起亮起来以后气质会更完整。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Wild_Goose_Pagoda.jpg",
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Giant_Wild_Goose_Pagoda%2C_Xi%27an.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-05 12:00:00",
                "updated_at": "2026-05-05 12:00:00",
            }
        ],
    },
]





EXTRA_SEED_TRAVEL_NOTES = [
    {
        "id": 1101,
        "user_id": 1,
        "title": "扩展游记01：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
        "intro": "这是一条扩展种子线路，编号01，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号01线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 4.0,
        "rating_count": 5,
        "view_count": 67,
        "created_at": "2026-05-06 08:00:00",
        "reviews": [
            {
                "id": 3001,
                "spot_id": 3,
                "score": 4,
                "content": "第01篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
                ],
                "display_order": 1,
                "created_at": "2026-05-06 08:40:00",
                "updated_at": "2026-05-06 08:40:00",
            }
        ],
    },
    {
        "id": 1102,
        "user_id": 2,
        "title": "扩展游记02：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
        "intro": "这是一条扩展种子线路，编号02，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号02线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 3.8,
        "rating_count": 4,
        "view_count": 52,
        "created_at": "2026-05-06 10:00:00",
        "reviews": [
            {
                "id": 3002,
                "spot_id": 5,
                "score": 4,
                "content": "第02篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-06 10:40:00",
                "updated_at": "2026-05-06 10:40:00",
            }
        ],
    },
    {
        "id": 1103,
        "user_id": 3,
        "title": "扩展游记03：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
        "intro": "这是一条扩展种子线路，编号03，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号03线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 4.2,
        "rating_count": 7,
        "view_count": 89,
        "created_at": "2026-05-06 12:00:00",
        "reviews": [
            {
                "id": 3003,
                "spot_id": 6,
                "score": 4,
                "content": "第03篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-06 12:40:00",
                "updated_at": "2026-05-06 12:40:00",
            }
        ],
    },
    {
        "id": 1104,
        "user_id": 4,
        "title": "扩展游记04：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
        "intro": "这是一条扩展种子线路，编号04，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号04线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 3.5,
        "rating_count": 3,
        "view_count": 41,
        "created_at": "2026-05-06 14:00:00",
        "reviews": [
            {
                "id": 3004,
                "spot_id": 7,
                "score": 4,
                "content": "第04篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-06 14:40:00",
                "updated_at": "2026-05-06 14:40:00",
            }
        ],
    },
    {
        "id": 1105,
        "user_id": 5,
        "title": "扩展游记05：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Wuzhen%2C_Watertown.jpg",
        "intro": "这是一条扩展种子线路，编号05，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号05线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 4.1,
        "rating_count": 6,
        "view_count": 73,
        "created_at": "2026-05-06 16:00:00",
        "reviews": [
            {
                "id": 3005,
                "spot_id": 15,
                "score": 4,
                "content": "第05篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Wuzhen%2C_Watertown.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-06 16:40:00",
                "updated_at": "2026-05-06 16:40:00",
            }
        ],
    },
    {
        "id": 1106,
        "user_id": 6,
        "title": "扩展游记06：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Beijing%2C_Summer_Palace_%286170361562%29.jpg",
        "intro": "这是一条扩展种子线路，编号06，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号06线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 3.9,
        "rating_count": 5,
        "view_count": 58,
        "created_at": "2026-05-06 18:00:00",
        "reviews": [
            {
                "id": 3006,
                "spot_id": 30,
                "score": 4,
                "content": "第06篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Beijing%2C_Summer_Palace_%286170361562%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-06 18:40:00",
                "updated_at": "2026-05-06 18:40:00",
            }
        ],
    },
    {
        "id": 1107,
        "user_id": 7,
        "title": "扩展游记07：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/The_Humble_Administrator%27s_Garden%2C_Suzhou%2C_China_%2837825378061%29.jpg",
        "intro": "这是一条扩展种子线路，编号07，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号07线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 4.3,
        "rating_count": 4,
        "view_count": 45,
        "created_at": "2026-05-06 20:00:00",
        "reviews": [
            {
                "id": 3007,
                "spot_id": 32,
                "score": 4,
                "content": "第07篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/The_Humble_Administrator%27s_Garden%2C_Suzhou%2C_China_%2837825378061%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-06 20:40:00",
                "updated_at": "2026-05-06 20:40:00",
            }
        ],
    },
    {
        "id": 1108,
        "user_id": 8,
        "title": "扩展游记08：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Wild_Goose_Pagoda.jpg",
        "intro": "这是一条扩展种子线路，编号08，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号08线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 3.7,
        "rating_count": 3,
        "view_count": 37,
        "created_at": "2026-05-06 22:00:00",
        "reviews": [
            {
                "id": 3008,
                "spot_id": 33,
                "score": 4,
                "content": "第08篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Wild_Goose_Pagoda.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-06 22:40:00",
                "updated_at": "2026-05-06 22:40:00",
            }
        ],
    },
    {
        "id": 1109,
        "user_id": 9,
        "title": "扩展游记09：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_-_Hangzhou%2C_China.jpg",
        "intro": "这是一条扩展种子线路，编号09，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号09线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 4.0,
        "rating_count": 6,
        "view_count": 62,
        "created_at": "2026-05-07 00:00:00",
        "reviews": [
            {
                "id": 3009,
                "spot_id": 38,
                "score": 4,
                "content": "第09篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_-_Hangzhou%2C_China.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 00:40:00",
                "updated_at": "2026-05-07 00:40:00",
            }
        ],
    },
    {
        "id": 1110,
        "user_id": 10,
        "title": "扩展游记10：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
        "intro": "这是一条扩展种子线路，编号10，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号10线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 3.6,
        "rating_count": 4,
        "view_count": 48,
        "created_at": "2026-05-07 02:00:00",
        "reviews": [
            {
                "id": 3010,
                "spot_id": 3,
                "score": 4,
                "content": "第10篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 02:40:00",
                "updated_at": "2026-05-07 02:40:00",
            }
        ],
    },
    {
        "id": 1111,
        "user_id": 11,
        "title": "扩展游记11：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
        "intro": "这是一条扩展种子线路，编号11，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号11线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 4.4,
        "rating_count": 5,
        "view_count": 55,
        "created_at": "2026-05-07 04:00:00",
        "reviews": [
            {
                "id": 3011,
                "spot_id": 5,
                "score": 4,
                "content": "第11篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 04:40:00",
                "updated_at": "2026-05-07 04:40:00",
            }
        ],
    },
    {
        "id": 1112,
        "user_id": 12,
        "title": "扩展游记12：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
        "intro": "这是一条扩展种子线路，编号12，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号12线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 3.8,
        "rating_count": 4,
        "view_count": 42,
        "created_at": "2026-05-07 06:00:00",
        "reviews": [
            {
                "id": 3012,
                "spot_id": 6,
                "score": 4,
                "content": "第12篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 06:40:00",
                "updated_at": "2026-05-07 06:40:00",
            }
        ],
    },
    {
        "id": 1113,
        "user_id": 13,
        "title": "扩展游记13：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
        "intro": "这是一条扩展种子线路，编号13，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号13线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "rating_avg": 4.1,
        "rating_count": 5,
        "view_count": 51,
        "created_at": "2026-05-07 08:00:00",
        "reviews": [
            {
                "id": 3013,
                "spot_id": 7,
                "score": 4,
                "content": "第13篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 08:40:00",
                "updated_at": "2026-05-07 08:40:00",
            }
        ],
    },
    {
        "id": 1114,
        "user_id": 1,
        "title": "扩展游记14：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Wuzhen%2C_Watertown.jpg",
        "intro": "这是一条扩展种子线路，编号14，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "rating_avg": 4.2,
        "rating_count": 6,
        "view_count": 63,
        "outro": "编号14线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-07 10:00:00",
        "reviews": [
            {
                "id": 3014,
                "spot_id": 15,
                "score": 4,
                "content": "第14篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Wuzhen%2C_Watertown.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 10:40:00",
                "updated_at": "2026-05-07 10:40:00",
            }
        ],
    },
    {
        "id": 1115,
        "user_id": 2,
        "title": "扩展游记15：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Beijing%2C_Summer_Palace_%286170361562%29.jpg",
        "intro": "这是一条扩展种子线路，编号15，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号15线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-07 12:00:00",
        "reviews": [
            {
                "id": 3015,
                "spot_id": 30,
                "score": 4,
                "content": "第15篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Beijing%2C_Summer_Palace_%286170361562%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 12:40:00",
                "updated_at": "2026-05-07 12:40:00",
            }
        ],
    },
    {
        "id": 1116,
        "user_id": 3,
        "title": "扩展游记16：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/The_Humble_Administrator%27s_Garden%2C_Suzhou%2C_China_%2837825378061%29.jpg",
        "intro": "这是一条扩展种子线路，编号16，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号16线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-07 14:00:00",
        "reviews": [
            {
                "id": 3016,
                "spot_id": 32,
                "score": 4,
                "content": "第16篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/The_Humble_Administrator%27s_Garden%2C_Suzhou%2C_China_%2837825378061%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 14:40:00",
                "updated_at": "2026-05-07 14:40:00",
            }
        ],
    },
    {
        "id": 1117,
        "user_id": 4,
        "title": "扩展游记17：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Wild_Goose_Pagoda.jpg",
        "intro": "这是一条扩展种子线路，编号17，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号17线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-07 16:00:00",
        "reviews": [
            {
                "id": 3017,
                "spot_id": 33,
                "score": 4,
                "content": "第17篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Wild_Goose_Pagoda.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 16:40:00",
                "updated_at": "2026-05-07 16:40:00",
            }
        ],
    },
    {
        "id": 1118,
        "user_id": 5,
        "title": "扩展游记18：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_-_Hangzhou%2C_China.jpg",
        "intro": "这是一条扩展种子线路，编号18，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号18线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-07 18:00:00",
        "reviews": [
            {
                "id": 3018,
                "spot_id": 38,
                "score": 4,
                "content": "第18篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_-_Hangzhou%2C_China.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 18:40:00",
                "updated_at": "2026-05-07 18:40:00",
            }
        ],
    },
    {
        "id": 1119,
        "user_id": 6,
        "title": "扩展游记19：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
        "intro": "这是一条扩展种子线路，编号19，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号19线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-07 20:00:00",
        "reviews": [
            {
                "id": 3019,
                "spot_id": 3,
                "score": 4,
                "content": "第19篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 20:40:00",
                "updated_at": "2026-05-07 20:40:00",
            }
        ],
    },
    {
        "id": 1120,
        "user_id": 7,
        "title": "扩展游记20：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
        "intro": "这是一条扩展种子线路，编号20，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号20线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-07 22:00:00",
        "reviews": [
            {
                "id": 3020,
                "spot_id": 5,
                "score": 4,
                "content": "第20篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-07 22:40:00",
                "updated_at": "2026-05-07 22:40:00",
            }
        ],
    },
    {
        "id": 1121,
        "user_id": 8,
        "title": "扩展游记21：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
        "intro": "这是一条扩展种子线路，编号21，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号21线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 00:00:00",
        "reviews": [
            {
                "id": 3021,
                "spot_id": 6,
                "score": 4,
                "content": "第21篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 00:40:00",
                "updated_at": "2026-05-08 00:40:00",
            }
        ],
    },
    {
        "id": 1122,
        "user_id": 9,
        "title": "扩展游记22：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
        "intro": "这是一条扩展种子线路，编号22，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号22线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 02:00:00",
        "reviews": [
            {
                "id": 3022,
                "spot_id": 7,
                "score": 4,
                "content": "第22篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 02:40:00",
                "updated_at": "2026-05-08 02:40:00",
            }
        ],
    },
    {
        "id": 1123,
        "user_id": 10,
        "title": "扩展游记23：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Wuzhen%2C_Watertown.jpg",
        "intro": "这是一条扩展种子线路，编号23，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号23线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 04:00:00",
        "reviews": [
            {
                "id": 3023,
                "spot_id": 15,
                "score": 4,
                "content": "第23篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Wuzhen%2C_Watertown.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 04:40:00",
                "updated_at": "2026-05-08 04:40:00",
            }
        ],
    },
    {
        "id": 1124,
        "user_id": 11,
        "title": "扩展游记24：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Beijing%2C_Summer_Palace_%286170361562%29.jpg",
        "intro": "这是一条扩展种子线路，编号24，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号24线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 06:00:00",
        "reviews": [
            {
                "id": 3024,
                "spot_id": 30,
                "score": 4,
                "content": "第24篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Beijing%2C_Summer_Palace_%286170361562%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 06:40:00",
                "updated_at": "2026-05-08 06:40:00",
            }
        ],
    },
    {
        "id": 1125,
        "user_id": 12,
        "title": "扩展游记25：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/The_Humble_Administrator%27s_Garden%2C_Suzhou%2C_China_%2837825378061%29.jpg",
        "intro": "这是一条扩展种子线路，编号25，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号25线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 08:00:00",
        "reviews": [
            {
                "id": 3025,
                "spot_id": 32,
                "score": 4,
                "content": "第25篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/The_Humble_Administrator%27s_Garden%2C_Suzhou%2C_China_%2837825378061%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 08:40:00",
                "updated_at": "2026-05-08 08:40:00",
            }
        ],
    },
    {
        "id": 1126,
        "user_id": 13,
        "title": "扩展游记26：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Wild_Goose_Pagoda.jpg",
        "intro": "这是一条扩展种子线路，编号26，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号26线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 10:00:00",
        "reviews": [
            {
                "id": 3026,
                "spot_id": 33,
                "score": 4,
                "content": "第26篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Wild_Goose_Pagoda.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 10:40:00",
                "updated_at": "2026-05-08 10:40:00",
            }
        ],
    },
    {
        "id": 1127,
        "user_id": 1,
        "title": "扩展游记27：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_-_Hangzhou%2C_China.jpg",
        "intro": "这是一条扩展种子线路，编号27，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号27线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 12:00:00",
        "reviews": [
            {
                "id": 3027,
                "spot_id": 38,
                "score": 4,
                "content": "第27篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_-_Hangzhou%2C_China.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 12:40:00",
                "updated_at": "2026-05-08 12:40:00",
            }
        ],
    },
    {
        "id": 1128,
        "user_id": 2,
        "title": "扩展游记28：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
        "intro": "这是一条扩展种子线路，编号28，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号28线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 14:00:00",
        "reviews": [
            {
                "id": 3028,
                "spot_id": 3,
                "score": 4,
                "content": "第28篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 14:40:00",
                "updated_at": "2026-05-08 14:40:00",
            }
        ],
    },
    {
        "id": 1129,
        "user_id": 3,
        "title": "扩展游记29：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
        "intro": "这是一条扩展种子线路，编号29，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号29线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 16:00:00",
        "reviews": [
            {
                "id": 3029,
                "spot_id": 5,
                "score": 4,
                "content": "第29篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 16:40:00",
                "updated_at": "2026-05-08 16:40:00",
            }
        ],
    },
    {
        "id": 1130,
        "user_id": 4,
        "title": "扩展游记30：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
        "intro": "这是一条扩展种子线路，编号30，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号30线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 18:00:00",
        "reviews": [
            {
                "id": 3030,
                "spot_id": 6,
                "score": 4,
                "content": "第30篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 18:40:00",
                "updated_at": "2026-05-08 18:40:00",
            }
        ],
    },
    {
        "id": 1131,
        "user_id": 5,
        "title": "扩展游记31：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
        "intro": "这是一条扩展种子线路，编号31，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号31线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 20:00:00",
        "reviews": [
            {
                "id": 3031,
                "spot_id": 7,
                "score": 4,
                "content": "第31篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 20:40:00",
                "updated_at": "2026-05-08 20:40:00",
            }
        ],
    },
    {
        "id": 1132,
        "user_id": 6,
        "title": "扩展游记32：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Wuzhen%2C_Watertown.jpg",
        "intro": "这是一条扩展种子线路，编号32，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号32线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-08 22:00:00",
        "reviews": [
            {
                "id": 3032,
                "spot_id": 15,
                "score": 4,
                "content": "第32篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Wuzhen%2C_Watertown.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-08 22:40:00",
                "updated_at": "2026-05-08 22:40:00",
            }
        ],
    },
    {
        "id": 1133,
        "user_id": 7,
        "title": "扩展游记33：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Beijing%2C_Summer_Palace_%286170361562%29.jpg",
        "intro": "这是一条扩展种子线路，编号33，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号33线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-09 00:00:00",
        "reviews": [
            {
                "id": 3033,
                "spot_id": 30,
                "score": 4,
                "content": "第33篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Beijing%2C_Summer_Palace_%286170361562%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-09 00:40:00",
                "updated_at": "2026-05-09 00:40:00",
            }
        ],
    },
    {
        "id": 1134,
        "user_id": 8,
        "title": "扩展游记34：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/The_Humble_Administrator%27s_Garden%2C_Suzhou%2C_China_%2837825378061%29.jpg",
        "intro": "这是一条扩展种子线路，编号34，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号34线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-09 02:00:00",
        "reviews": [
            {
                "id": 3034,
                "spot_id": 32,
                "score": 4,
                "content": "第34篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/The_Humble_Administrator%27s_Garden%2C_Suzhou%2C_China_%2837825378061%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-09 02:40:00",
                "updated_at": "2026-05-09 02:40:00",
            }
        ],
    },
    {
        "id": 1135,
        "user_id": 9,
        "title": "扩展游记35：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Wild_Goose_Pagoda.jpg",
        "intro": "这是一条扩展种子线路，编号35，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号35线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-09 04:00:00",
        "reviews": [
            {
                "id": 3035,
                "spot_id": 33,
                "score": 4,
                "content": "第35篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Wild_Goose_Pagoda.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-09 04:40:00",
                "updated_at": "2026-05-09 04:40:00",
            }
        ],
    },
    {
        "id": 1136,
        "user_id": 10,
        "title": "扩展游记36：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_-_Hangzhou%2C_China.jpg",
        "intro": "这是一条扩展种子线路，编号36，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号36线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-09 06:00:00",
        "reviews": [
            {
                "id": 3036,
                "spot_id": 38,
                "score": 4,
                "content": "第36篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_-_Hangzhou%2C_China.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-09 06:40:00",
                "updated_at": "2026-05-09 06:40:00",
            }
        ],
    },
    {
        "id": 1137,
        "user_id": 11,
        "title": "扩展游记37：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
        "intro": "这是一条扩展种子线路，编号37，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号37线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-09 08:00:00",
        "reviews": [
            {
                "id": 3037,
                "spot_id": 3,
                "score": 4,
                "content": "第37篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Forbidden_City_Beijing_Shenwumen_Gate.JPG",
                ],
                "display_order": 1,
                "created_at": "2026-05-09 08:40:00",
                "updated_at": "2026-05-09 08:40:00",
            }
        ],
    },
    {
        "id": 1138,
        "user_id": 12,
        "title": "扩展游记38：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
        "intro": "这是一条扩展种子线路，编号38，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号38线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-09 10:00:00",
        "reviews": [
            {
                "id": 3038,
                "spot_id": 5,
                "score": 4,
                "content": "第38篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Temple_of_Heaven_-_Hall_of_Prayer_for_Good_Harvests.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-09 10:40:00",
                "updated_at": "2026-05-09 10:40:00",
            }
        ],
    },
    {
        "id": 1139,
        "user_id": 13,
        "title": "扩展游记39：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
        "intro": "这是一条扩展种子线路，编号39，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号39线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-09 12:00:00",
        "reviews": [
            {
                "id": 3039,
                "spot_id": 6,
                "score": 4,
                "content": "第39篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/Badaling_Great_Wall_%286170369160%29.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-09 12:40:00",
                "updated_at": "2026-05-09 12:40:00",
            }
        ],
    },
    {
        "id": 1140,
        "user_id": 1,
        "title": "扩展游记40：城市与景观半日线",
        "cover_image": "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
        "intro": "这是一条扩展种子线路，编号40，行程以步行为主，节奏偏慢，适合拍照和轻松打卡。",
        "outro": "编号40线路整体可在半天内完成，适合作为演示数据与推荐排序测试样本。",
        "created_at": "2026-05-09 14:00:00",
        "reviews": [
            {
                "id": 3040,
                "spot_id": 7,
                "score": 4,
                "content": "第40篇游记在该景点停留约1小时，现场视野和动线都比较友好，适合作为公开流测试数据。",
                "images": [
                    "https://commons.wikimedia.org/wiki/Special:FilePath/West_Lake_IMG_8793_leifeng_pagoda.jpg",
                ],
                "display_order": 1,
                "created_at": "2026-05-09 14:40:00",
                "updated_at": "2026-05-09 14:40:00",
            }
        ],
    }
]

SEED_TRAVEL_NOTES += EXTRA_SEED_TRAVEL_NOTES

@dataclass(frozen=True)
class ParsedCreateTable:
    name: str
    statement: str
    columns: dict[str, str]





@dataclass(frozen=True)
class ParsedSchema:
    create_database_statement: str | None
    create_tables: list[ParsedCreateTable]
    drop_trigger_statements: list[str]
    create_trigger_statements: list[str]





@dataclass(frozen=True)
class SchemaGaps:
    missing_tables: tuple[str, ...]
    missing_columns: dict[str, tuple[str, ...]]
    missing_triggers: tuple[str, ...]

    @property
    def is_complete(self) -> bool:
        return (
            not self.missing_tables
            and not self.missing_columns
            and not self.missing_triggers
        )


def _build_urls() -> tuple[str, str]:
    server_url = (
        f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/mysql?charset={DB_CHARSET}"
    )
    db_url = (
        f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset={DB_CHARSET}"
    )
    return server_url, db_url


def _parse_dt(value: str | None) -> datetime | None:
    if value is None:
        return None
    return datetime.fromisoformat(value)


async def _fetch_table_columns(conn, table_name: str) -> set[str]:
    result = await conn.execute(
        text(
            """
            SELECT COLUMN_NAME
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = :table_name
            """
        ),
        {"table_name": table_name},
    )
    return {row[0] for row in result.fetchall()}


async def _is_auto_increment_column(conn, table_name: str, column_name: str) -> bool:
    result = await conn.execute(
        text(
            """
            SELECT EXTRA
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = :table_name
              AND COLUMN_NAME = :column_name
            """
        ),
        {"table_name": table_name, "column_name": column_name},
    )
    row = result.first()
    if row is None:
        return False
    return "auto_increment" in str(row[0]).lower()


async def _ensure_auto_increment_primary_keys(conn, table_names: tuple[str, ...]) -> None:
    for table_name in table_names:
        existing_columns = await _fetch_table_columns(conn, table_name)
        if "id" not in existing_columns:
            continue
        if await _is_auto_increment_column(conn, table_name, "id"):
            continue
        await conn.exec_driver_sql(
            f"ALTER TABLE `{table_name}` MODIFY COLUMN `id` BIGINT NOT NULL AUTO_INCREMENT"
        )


def _split_sql_items(body: str) -> list[str]:
    items: list[str] = []
    chunk: list[str] = []
    depth = 0
    in_single_quote = False
    in_backtick = False
    index = 0

    while index < len(body):
        char = body[index]
        next_char = body[index + 1] if index + 1 < len(body) else ""

        if in_single_quote:
            chunk.append(char)
            if char == "'" and next_char == "'":
                chunk.append(next_char)
                index += 2
                continue
            if char == "'":
                in_single_quote = False
            index += 1
            continue

        if in_backtick:
            chunk.append(char)
            if char == "`":
                in_backtick = False
            index += 1
            continue

        if char == "'":
            in_single_quote = True
            chunk.append(char)
            index += 1
            continue

        if char == "`":
            in_backtick = True
            chunk.append(char)
            index += 1
            continue

        if char == "(":
            depth += 1
            chunk.append(char)
            index += 1
            continue

        if char == ")":
            depth -= 1
            chunk.append(char)
            index += 1
            continue

        if char == "," and depth == 0:
            item = "".join(chunk).strip()
            if item:
                items.append(item)
            chunk = []
            index += 1
            continue

        chunk.append(char)
        index += 1

    tail = "".join(chunk).strip()
    if tail:
        items.append(tail)
    return items


def _extract_create_table_body(statement: str) -> str:
    start = statement.find("(")
    if start < 0:
        raise ValueError("CREATE TABLE statement missing opening parenthesis")

    depth = 0
    in_single_quote = False
    in_backtick = False
    index = start

    while index < len(statement):
        char = statement[index]
        next_char = statement[index + 1] if index + 1 < len(statement) else ""

        if in_single_quote:
            if char == "'" and next_char == "'":
                index += 2
                continue
            if char == "'":
                in_single_quote = False
            index += 1
            continue

        if in_backtick:
            if char == "`":
                in_backtick = False
            index += 1
            continue

        if char == "'":
            in_single_quote = True
            index += 1
            continue

        if char == "`":
            in_backtick = True
            index += 1
            continue

        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return statement[start + 1 : index]
        index += 1

    raise ValueError("CREATE TABLE statement missing closing parenthesis")


def _parse_create_table(statement: str) -> ParsedCreateTable:
    match = CREATE_TABLE_NAME_RE.search(statement)
    if match is None:
        raise ValueError("Unable to parse CREATE TABLE name")

    body = _extract_create_table_body(statement)
    columns: dict[str, str] = {}
    for item in _split_sql_items(body):
        if not item.startswith("`"):
            continue
        column_name_end = item.find("`", 1)
        if column_name_end <= 1:
            continue
        column_name = item[1:column_name_end]
        columns[column_name] = item

    return ParsedCreateTable(
        name=match.group(1),
        statement=statement,
        columns=columns,
    )


def _parse_schema_sql(sql_text: str) -> ParsedSchema:
    statements: list[str] = []
    delimiter = ";"
    buffer: list[str] = []

    for raw_line in sql_text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        if stripped.upper().startswith("DELIMITER "):
            delimiter = stripped.split(None, 1)[1].strip()
            continue

        buffer.append(raw_line)
        current = "\n".join(buffer).rstrip()
        if current.endswith(delimiter):
            statement = current[: -len(delimiter)].strip()
            if statement and not statement.upper().startswith("USE "):
                statements.append(statement)
            buffer = []

    if buffer:
        statement = "\n".join(buffer).strip()
        if statement and not statement.upper().startswith("USE "):
            statements.append(statement)

    create_database_statement = next(
        (statement for statement in statements if statement.upper().startswith("CREATE DATABASE")),
        None,
    )
    create_tables = [
        _parse_create_table(statement)
        for statement in statements
        if statement.upper().startswith("CREATE TABLE")
    ]
    drop_trigger_statements = [
        statement for statement in statements if statement.upper().startswith("DROP TRIGGER")
    ]
    create_trigger_statements = [
        statement for statement in statements if statement.upper().startswith("CREATE TRIGGER")
    ]
    return ParsedSchema(
        create_database_statement=create_database_statement,
        create_tables=create_tables,
        drop_trigger_statements=drop_trigger_statements,
        create_trigger_statements=create_trigger_statements,
    )


async def _inspect_schema_gaps(conn, parsed_schema: ParsedSchema) -> SchemaGaps:
    existing_tables_result = await conn.execute(
        text(
            """
            SELECT TABLE_NAME
            FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_SCHEMA = DATABASE()
            """
        )
    )
    existing_tables = {str(row[0]).lower() for row in existing_tables_result.fetchall()}

    missing_tables = tuple(
        table.name
        for table in parsed_schema.create_tables
        if table.name.lower() not in existing_tables
    )

    missing_columns: dict[str, tuple[str, ...]] = {}
    for table in parsed_schema.create_tables:
        if table.name.lower() not in existing_tables:
            continue
        existing_columns = {column.lower() for column in await _fetch_table_columns(conn, table.name)}
        missing = tuple(
            column_name
            for column_name in table.columns
            if column_name.lower() not in existing_columns
        )
        if missing:
            missing_columns[table.name] = missing

    existing_triggers_result = await conn.execute(
        text(
            """
            SELECT TRIGGER_NAME
            FROM INFORMATION_SCHEMA.TRIGGERS
            WHERE TRIGGER_SCHEMA = DATABASE()
            """
        )
    )
    existing_triggers = {str(row[0]).lower() for row in existing_triggers_result.fetchall()}
    expected_triggers = []
    for statement in parsed_schema.create_trigger_statements:
        match = CREATE_TRIGGER_NAME_RE.search(statement)
        if match is not None:
            expected_triggers.append(match.group(1))

    missing_triggers = tuple(
        trigger_name
        for trigger_name in expected_triggers
        if trigger_name.lower() not in existing_triggers
    )
    return SchemaGaps(
        missing_tables=missing_tables,
        missing_columns=missing_columns,
        missing_triggers=missing_triggers,
    )


async def ensure_schema(server_url: str, db_url: str) -> None:
    parsed_schema = _parse_schema_sql(SCHEMA_SQL_PATH.read_text(encoding="utf-8"))

    if parsed_schema.create_database_statement is not None:
        server_engine = create_async_engine(server_url, echo=False)
        async with server_engine.begin() as conn:
            await conn.exec_driver_sql(parsed_schema.create_database_statement)
        await server_engine.dispose()

    db_engine = create_async_engine(db_url, echo=False)
    async with db_engine.begin() as conn:
        initial_gaps = await _inspect_schema_gaps(conn, parsed_schema)
        if not initial_gaps.is_complete:
            for table in parsed_schema.create_tables:
                await conn.exec_driver_sql(table.statement)

            refreshed_gaps = await _inspect_schema_gaps(conn, parsed_schema)
            create_table_map = {table.name: table for table in parsed_schema.create_tables}
            for table_name, column_names in refreshed_gaps.missing_columns.items():
                table = create_table_map[table_name]
                for column_name in column_names:
                    await conn.exec_driver_sql(
                        f"ALTER TABLE `{table_name}` ADD COLUMN {table.columns[column_name]}"
                    )

            final_table_gaps = await _inspect_schema_gaps(conn, parsed_schema)
            if (
                initial_gaps.missing_tables
                or initial_gaps.missing_columns
                or initial_gaps.missing_triggers
                or final_table_gaps.missing_triggers
            ):
                for statement in parsed_schema.drop_trigger_statements:
                    await conn.exec_driver_sql(statement)
                for statement in parsed_schema.create_trigger_statements:
                    await conn.exec_driver_sql(statement)

            await _ensure_auto_increment_primary_keys(conn, AUTO_INCREMENT_ID_TABLES)

            remaining_gaps = await _inspect_schema_gaps(conn, parsed_schema)
            if not remaining_gaps.is_complete:
                raise RuntimeError(
                    "schema.sql automatic repair did not complete successfully: "
                    f"missing_tables={remaining_gaps.missing_tables}, "
                    f"missing_columns={remaining_gaps.missing_columns}, "
                    f"missing_triggers={remaining_gaps.missing_triggers}"
                )

    await db_engine.dispose()


async def load_data(db_url: str) -> int:
    rng = random.Random(0)

    rows: list[dict] = []
    with ID2NAME_CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            k = rng.randint(1, 5)
            tags = rng.sample(TAGS_CANDIDATES, k=k)
            rating_count = rng.randint(1, 500)
            rating_total = rng.randint(rating_count, rating_count * 5)
            rating_avg = round(rating_total / rating_count, 1)

            rows.append(
                {
                    "id": int(r["id"]),
                    "name": r["name"],
                    "initial": r["initial"],
                    "rating_avg": rating_avg,
                    "rating_total": rating_total,
                    "rating_count": rating_count,
                    "tag": json.dumps(tags, ensure_ascii=False),
                    "description": r["description"],
                }
            )

    if not rows:
        return 0

    db_engine = create_async_engine(db_url, echo=False)
    async with db_engine.begin() as conn:
        navigation_columns = await _fetch_table_columns(conn, "Navigation")
        if "rating_total" in navigation_columns:
            await conn.execute(
                text(
                    """
                    INSERT INTO Navigation
                      (id, name, initial, rating_avg, rating_total, rating_count, tag, description)
                    VALUES
                      (:id, :name, :initial, :rating_avg, :rating_total, :rating_count, CAST(:tag AS JSON), :description)
                    ON DUPLICATE KEY UPDATE
                      name = VALUES(name),
                      initial = VALUES(initial),
                      rating_avg = VALUES(rating_avg),
                      rating_total = VALUES(rating_total),
                      rating_count = VALUES(rating_count),
                      tag = VALUES(tag),
                      description = VALUES(description)
                    """
                ),
                rows,
            )
        else:
            await conn.execute(
                text(
                    """
                    INSERT INTO Navigation
                      (id, name, initial, rating_avg, rating_count, tag, description)
                    VALUES
                      (:id, :name, :initial, :rating_avg, :rating_count, CAST(:tag AS JSON), :description)
                    ON DUPLICATE KEY UPDATE
                      name = VALUES(name),
                      initial = VALUES(initial),
                      rating_avg = VALUES(rating_avg),
                      rating_count = VALUES(rating_count),
                      tag = VALUES(tag),
                      description = VALUES(description)
                    """
                ),
                rows,
            )

    await db_engine.dispose()
    return len(rows)


async def load_test_users(db_url: str) -> int:
    rows = [
        {
            "id": user["id"],
            "phone": user["phone"],
            "password": pwd_context.hash(user["password"]),
            "nickname": user["nickname"],
            "tag": json.dumps(user["tag"], ensure_ascii=False) if user["tag"] else None,
            "visited_spots": json.dumps(user["visited_spots"], ensure_ascii=False),
        }
        for user in TEST_USERS
    ]

    db_engine = create_async_engine(db_url, echo=False)
    async with db_engine.begin() as conn:
        await conn.execute(
            text(
                """
                INSERT INTO User
                  (id, phone, password, nickname, tag, visited_spots)
                VALUES
                  (:id, :phone, :password, :nickname, CAST(:tag AS JSON), CAST(:visited_spots AS JSON))
                ON DUPLICATE KEY UPDATE
                  phone = VALUES(phone),
                  password = VALUES(password),
                  nickname = VALUES(nickname),
                  tag = VALUES(tag),
                  visited_spots = VALUES(visited_spots)
                """
            ),
            rows,
        )

    await db_engine.dispose()
    return len(rows)


async def load_seed_travel_notes(db_url: str) -> tuple[int, int]:
    note_rows = []
    review_rows = []
    spot_ids: set[int] = set()

    for note in SEED_TRAVEL_NOTES:
        note_rows.append(
            {
                "id": note["id"],
                "user_id": note["user_id"],
                "title": note["title"],
                "cover_image": note["cover_image"],
                "intro": encode_text_to_binary(note["intro"]),
                "outro": encode_text_to_binary(note["outro"]),
                "outro_video": note.get("outro_video"),
                "rating_avg": note.get("rating_avg", 0.0),
                "rating_count": note.get("rating_count", 0),
                "view_count": note.get("view_count", 0),
                "created_at": _parse_dt(note["created_at"]),
            }
        )

        for review in note["reviews"]:
            spot_ids.add(review["spot_id"])
            review_rows.append(
                {
                    "id": review["id"],
                    "travel_note_id": note["id"],
                    "spot_id": review["spot_id"],
                    "score": review["score"],
                    "content": encode_text_to_binary(review["content"]),
                    "images": json.dumps(review["images"], ensure_ascii=False),
                    "display_order": review["display_order"],
                    "created_at": _parse_dt(review["created_at"]),
                    "updated_at": _parse_dt(review["updated_at"]),
                }
            )

    db_engine = create_async_engine(db_url, echo=False)
    async with db_engine.begin() as conn:
        navigation_columns = await _fetch_table_columns(conn, "Navigation")
        has_rating_total = "rating_total" in navigation_columns

        await conn.execute(
            text(
                """
                INSERT INTO TravelNote
                  (id, user_id, title, cover_image, intro, outro, outro_video, rating_avg, rating_count, view_count, created_at)
                VALUES
                  (:id, :user_id, :title, :cover_image, :intro, :outro, :outro_video, :rating_avg, :rating_count, :view_count, :created_at)
                ON DUPLICATE KEY UPDATE
                  user_id = VALUES(user_id),
                  title = VALUES(title),
                  cover_image = VALUES(cover_image),
                  intro = VALUES(intro),
                  outro = VALUES(outro),
                  outro_video = VALUES(outro_video),
                  rating_avg = VALUES(rating_avg),
                  rating_count = VALUES(rating_count),
                  view_count = VALUES(view_count),
                  created_at = VALUES(created_at)
                """
            ),
            note_rows,
        )
        await conn.execute(
            text(
                """
                INSERT INTO SpotReview
                  (id, travel_note_id, spot_id, score, content, images, display_order, created_at, updated_at)
                VALUES
                  (:id, :travel_note_id, :spot_id, :score, :content, CAST(:images AS JSON), :display_order, :created_at, :updated_at)
                ON DUPLICATE KEY UPDATE
                  travel_note_id = VALUES(travel_note_id),
                  spot_id = VALUES(spot_id),
                  score = VALUES(score),
                  content = VALUES(content),
                  images = VALUES(images),
                  display_order = VALUES(display_order),
                  created_at = VALUES(created_at),
                  updated_at = VALUES(updated_at)
                """
            ),
            review_rows,
        )

        for spot_id in sorted(spot_ids):
            if has_rating_total:
                await conn.execute(
                    text(
                        """
                        UPDATE Navigation AS n
                        JOIN (
                          SELECT
                            :spot_id AS spot_id,
                            COALESCE(SUM(score), 0) AS rating_total,
                            COUNT(*) AS rating_count
                          FROM SpotReview
                          WHERE spot_id = :spot_id
                        ) AS agg
                          ON agg.spot_id = n.id
                        SET
                          n.rating_total = agg.rating_total,
                          n.rating_count = agg.rating_count,
                          n.rating_avg = CASE
                            WHEN agg.rating_count <= 0 THEN 0.0
                            ELSE ROUND(agg.rating_total / agg.rating_count, 1)
                          END
                        WHERE n.id = :spot_id
                        """
                    ),
                    {"spot_id": spot_id},
                )
            else:
                await conn.execute(
                    text(
                        """
                        UPDATE Navigation AS n
                        JOIN (
                          SELECT
                            :spot_id AS spot_id,
                            COUNT(*) AS rating_count,
                            COALESCE(ROUND(AVG(score), 1), 0.0) AS rating_avg
                          FROM SpotReview
                          WHERE spot_id = :spot_id
                        ) AS agg
                          ON agg.spot_id = n.id
                        SET
                          n.rating_count = agg.rating_count,
                          n.rating_avg = agg.rating_avg
                        WHERE n.id = :spot_id
                        """
                    ),
                    {"spot_id": spot_id},
                )

        # 插入游记评分数据
        rating_rows = []
        for note in SEED_TRAVEL_NOTES:
            if note.get("rating_count", 0) > 0:
                # 为每个游记生成评分记录
                for i in range(note["rating_count"]):
                    user_id = (i % 13) + 1  # 循环使用用户ID
                    rating_rows.append({
                        "travel_note_id": note["id"],
                        "user_id": user_id,
                        "score": min(5, max(1, round(note["rating_avg"]))),  # 使用平均评分作为基准
                        "created_at": _parse_dt(note["created_at"]),
                        "updated_at": _parse_dt(note["created_at"]),
                    })

        if rating_rows:
            await conn.execute(
                text(
                    """
                    INSERT INTO TravelNoteRating
                      (travel_note_id, user_id, score, created_at, updated_at)
                    VALUES
                      (:travel_note_id, :user_id, :score, :created_at, :updated_at)
                    ON DUPLICATE KEY UPDATE
                      score = VALUES(score),
                      updated_at = VALUES(updated_at)
                    """
                ),
                rating_rows,
            )

    await db_engine.dispose()
    return len(note_rows), len(review_rows)


async def load_seed_tokens(db_url: str) -> int:
    rows = [
        {
            "id": token["id"],
            "user_id": token["user_id"],
            "token": token["token"],
            "expired_at": _parse_dt(token["expired_at"]),
            "revoked_at": _parse_dt(token["revoked_at"]),
            "created_at": _parse_dt(token["created_at"]),
        }
        for token in SEED_TOKENS
    ]

    db_engine = create_async_engine(db_url, echo=False)
    async with db_engine.begin() as conn:
        await conn.execute(
            text(
                """
                INSERT INTO Token
                  (id, user_id, token, expired_at, revoked_at, created_at)
                VALUES
                  (:id, :user_id, :token, :expired_at, :revoked_at, :created_at)
                ON DUPLICATE KEY UPDATE
                  user_id = VALUES(user_id),
                  token = VALUES(token),
                  expired_at = VALUES(expired_at),
                  revoked_at = VALUES(revoked_at),
                  created_at = VALUES(created_at)
                """
            ),
            rows,
        )

    await db_engine.dispose()
    return len(rows)


async def load_seed_travel_note_likes(db_url: str) -> int:
    rows = [
        {
            "id": item["id"],
            "travel_note_id": item["travel_note_id"],
            "user_id": item["user_id"],
            "created_at": _parse_dt(item["created_at"]),
        }
        for item in SEED_TRAVEL_NOTE_LIKES
    ]

    db_engine = create_async_engine(db_url, echo=False)
    async with db_engine.begin() as conn:
        await conn.execute(
            text(
                """
                INSERT INTO TravelNoteLike
                  (id, travel_note_id, user_id, created_at)
                VALUES
                  (:id, :travel_note_id, :user_id, :created_at)
                ON DUPLICATE KEY UPDATE
                  travel_note_id = VALUES(travel_note_id),
                  user_id = VALUES(user_id),
                  created_at = VALUES(created_at)
                """
            ),
            rows,
        )

    await db_engine.dispose()
    return len(rows)


async def main() -> None:
    server_url, db_url = _build_urls()
    await ensure_schema(server_url, db_url)
    n = await load_data(db_url)
    user_count = await load_test_users(db_url)
    note_count, review_count = await load_seed_travel_notes(db_url)
    like_count = await load_seed_travel_note_likes(db_url)
    token_count = await load_seed_tokens(db_url)
    print(f"loaded navigation rows: {n}")
    print(f"loaded test users: {user_count}")
    print(f"loaded seed travel notes: {note_count}")
    print(f"loaded seed spot reviews: {review_count}")
    print(f"loaded seed travel note likes: {like_count}")
    print(f"loaded seed tokens: {token_count}")
    print("test user credentials:")
    for user in TEST_USERS:
        print(
            f"  phone={user['phone']}  password={user['password']}  nickname={user['nickname']}"
        )


if __name__ == "__main__":
    asyncio.run(main())






