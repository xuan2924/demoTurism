from sqlalchemy import Column, Integer, String, DateTime, Float, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from models.database import Base

class User(Base):
    __tablename__ = "user"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password_hash = Column(String(128), nullable=False)
    email = Column(String(128), unique=True, nullable=False, index=True)
    interests = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    diaries = relationship("Diary", back_populates="user")


class ScenicArea(Base):
    __tablename__ = "scenic_area"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(128), nullable=False)
    category = Column(String(64), nullable=False)  # '景区', '校园'
    city = Column(String(64))
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    description = Column(Text)
    heat = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    tags = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    places = relationship("Place", back_populates="scenic_area")
    diaries = relationship("Diary", back_populates="scenic_area")
    foods = relationship("Food", back_populates="scenic_area")


class Place(Base):
    __tablename__ = "place"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(128), nullable=False)
    type = Column(String(20), nullable=False)  # 'building', 'facility'
    category = Column(String(64), nullable=False)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    scenic_id = Column(Integer, ForeignKey("scenic_area.id"), nullable=False)
    heat = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    tags = Column(JSON, default=list)
    description = Column(Text)
    
    scenic_area = relationship("ScenicArea", back_populates="places")
    edges_from = relationship("Edge", foreign_keys="Edge.from_id", back_populates="from_place")
    edges_to = relationship("Edge", foreign_keys="Edge.to_id", back_populates="to_place")


class Edge(Base):
    __tablename__ = "edge"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    from_id = Column(Integer, ForeignKey("place.id"), nullable=False)
    to_id = Column(Integer, ForeignKey("place.id"), nullable=False)
    distance = Column(Float, nullable=False)
    ideal_speed = Column(Float, nullable=False, default=1.4)
    congestion = Column(Float, default=1.0)
    road_type = Column(String(20), default="walk")  # 'walk', 'bike', 'cart'
    
    from_place = relationship("Place", foreign_keys=[from_id], back_populates="edges_from")
    to_place = relationship("Place", foreign_keys=[to_id], back_populates="edges_to")


class Diary(Base):
    __tablename__ = "diary"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    scenic_id = Column(Integer, ForeignKey("scenic_area.id"))
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    compressed_data = Column(Text)
    compress_map = Column(JSON)
    views = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    media_urls = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="diaries")
    scenic_area = relationship("ScenicArea", back_populates="diaries")


class Food(Base):
    __tablename__ = "food"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(128), nullable=False)
    scenic_id = Column(Integer, ForeignKey("scenic_area.id"), nullable=False)
    cuisine = Column(String(64), nullable=False)
    price_range = Column(String(20))
    rating = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    description = Column(Text)
    image_url = Column(String(500))
    tags = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    scenic_area = relationship("ScenicArea", back_populates="foods")
