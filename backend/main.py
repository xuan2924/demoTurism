from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from sqlalchemy.orm import Session
from sqlalchemy import text

from core.config import settings
from models.database import engine, get_db
from models.tables import Base
from core.graph_loader import initialize_graph
from api.diary import initialize_search_index

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("正在启动个性化旅游系统后端...")
    
    # 创建数据库表
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("数据库表创建成功")
    except Exception as e:
        logger.error(f"数据库表创建失败: {e}")
        raise
    
    # 初始化图数据
    try:
        db = next(get_db())
        initialize_graph(db)
        logger.info("图数据初始化成功")
        
        # 初始化搜索索引
        initialize_search_index(db)
        logger.info("搜索索引初始化成功")
        
        db.close()
    except Exception as e:
        logger.error(f"图数据初始化失败: {e}")
        # 不阻止应用启动，只记录错误
    
    logger.info("个性化旅游系统后端启动完成")
    
    yield
    
    # 关闭时执行
    logger.info("正在关闭个性化旅游系统后端...")

# 创建FastAPI应用
app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="个性化旅游系统后端API",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局异常处理
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """HTTP异常处理器"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.status_code,
            "msg": exc.detail,
            "data": None
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """通用异常处理器"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "msg": "服务器内部错误",
            "data": None
        }
    )

# 注册路由
from api.auth import router as auth_router
from api.places import router as places_router
from api.route import router as route_router
from api.nearby import router as nearby_router
from api.diary import router as diary_router
from api.food import router as food_router

app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(places_router, prefix=settings.API_V1_STR)
app.include_router(route_router, prefix=settings.API_V1_STR)
app.include_router(nearby_router, prefix=settings.API_V1_STR)
app.include_router(diary_router, prefix=settings.API_V1_STR)
app.include_router(food_router, prefix=settings.API_V1_STR)

# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "code": 200,
        "msg": "ok",
        "data": {
            "message": "欢迎使用个性化旅游系统API",
            "version": "1.0.0",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }

# 健康检查
@app.get("/health")
async def health_check():
    """健康检查接口"""
    try:
        # 检查数据库连接
        db = next(get_db())
        db.execute(text("SELECT 1"))
        db.close()
        
        # 检查图数据
        from core.graph_loader import get_global_graph
        graph = get_global_graph()
        node_count = graph.get_node_count()
        edge_count = graph.get_edge_count()
        
        return {
            "code": 200,
            "msg": "ok",
            "data": {
                "status": "healthy",
                "database": "connected",
                "graph": {
                    "nodes": node_count,
                    "edges": edge_count
                }
            }
        }
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "code": 503,
                "msg": f"服务不可用: {str(e)}",
                "data": None
            }
        )

# API信息
@app.get("/info")
async def api_info():
    """API信息"""
    return {
        "code": 200,
        "msg": "ok",
        "data": {
            "name": settings.PROJECT_NAME,
            "version": "1.0.0",
            "api_prefix": settings.API_V1_STR,
            "features": [
                "用户认证与授权",
                "景点信息管理",
                "智能路线规划",
                "附近设施查询",
                "旅游日记管理",
                "美食推荐",
                "全文搜索",
                "哈夫曼压缩"
            ],
            "algorithms": [
                "Dijkstra最短路径",
                "TSP动态规划",
                "Top-K推荐",
                "倒排索引",
                "BM25相关性评分"
            ]
        }
    }

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
