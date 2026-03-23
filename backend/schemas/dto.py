from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# User schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    email: EmailStr
    interests: Optional[List[str]] = []

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=64)
    email: Optional[EmailStr] = None
    interests: Optional[List[str]] = None

class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    token: str
    expires_in: int
    user: UserResponse

# ScenicArea schemas
class ScenicAreaBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    category: str = Field(..., min_length=1, max_length=64)
    city: Optional[str] = Field(None, max_length=64)
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    description: Optional[str] = None
    tags: Optional[List[str]] = []

class ScenicAreaCreate(ScenicAreaBase):
    pass

class ScenicAreaUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=128)
    category: Optional[str] = Field(None, min_length=1, max_length=64)
    city: Optional[str] = Field(None, max_length=64)
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lng: Optional[float] = Field(None, ge=-180, le=180)
    description: Optional[str] = None
    tags: Optional[List[str]] = None

class ScenicAreaResponse(ScenicAreaBase):
    id: int
    heat: int
    rating: float
    rating_count: int
    
    class Config:
        from_attributes = True

# Place schemas (internal spots: building / facility)
class PlaceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    type: str = Field(..., pattern="^(building|facility)$")
    category: str = Field(..., min_length=1, max_length=64)
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    scenic_id: Optional[int] = None
    tags: Optional[List[str]] = []

class PlaceCreate(PlaceBase):
    pass

class PlaceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=128)
    category: Optional[str] = Field(None, min_length=1, max_length=64)
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lng: Optional[float] = Field(None, ge=-180, le=180)
    scenic_id: Optional[int] = None
    tags: Optional[List[str]] = None

class PlaceResponse(PlaceBase):
    id: int
    heat: int
    rating: float
    rating_count: int
    
    class Config:
        from_attributes = True

# Edge schemas
class EdgeBase(BaseModel):
    from_id: int
    to_id: int
    distance: float = Field(..., gt=0)
    ideal_speed: float = Field(default=1.4, gt=0)
    congestion: float = Field(default=1.0, gt=0, le=1)
    road_type: str = Field(default="walk", pattern="^(walk|bike|cart)$")

class EdgeCreate(EdgeBase):
    pass

class EdgeResponse(EdgeBase):
    id: int
    
    class Config:
        from_attributes = True

# Diary schemas
class DiaryBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    scenic_id: Optional[int] = None
    media_urls: Optional[List[str]] = []

class DiaryCreate(DiaryBase):
    pass

class DiaryUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    scenic_id: Optional[int] = None
    media_urls: Optional[List[str]] = None

class DiaryResponse(DiaryBase):
    id: int
    user_id: int
    views: int
    rating: float
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Food schemas
class FoodBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    scenic_id: int
    cuisine: str = Field(..., min_length=1, max_length=64)
    price_range: Optional[str] = Field(None, pattern="^[$]{1,4}$")
    description: Optional[str] = None
    image_url: Optional[str] = None
    tags: Optional[List[str]] = []

class FoodCreate(FoodBase):
    pass

class FoodUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=128)
    scenic_id: Optional[int] = None
    cuisine: Optional[str] = Field(None, min_length=1, max_length=64)
    price_range: Optional[str] = Field(None, pattern="^[$]{1,4}$")
    description: Optional[str] = None
    image_url: Optional[str] = None
    tags: Optional[List[str]] = None

class FoodResponse(FoodBase):
    id: int
    rating: float
    rating_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Route planning schemas
class RoutePlanRequest(BaseModel):
    start_node: int
    end_nodes: List[int]
    strategy: str = Field(..., pattern="^(distance|time|multimodal|auto)$")
    vehicle: str = Field(default="walk", pattern="^(walk|bike|cart)$")
    return_to_start: bool = False

class RouteSegment(BaseModel):
    from_node: int
    to: int
    distance: float
    time: float
    road_type: str

class RouteResponse(BaseModel):
    path: List[int]
    total_distance: float
    total_time: float
    segments: List[RouteSegment]

# Common response schemas
class APIResponse(BaseModel):
    code: int = 200
    msg: str = "ok"
    data: Optional[Any] = None

class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int
