from sqlalchemy import Column, Integer, String, DateTime, Float, Text, Boolean, ForeignKey, JSON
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
    
    # Relationships
    diaries = relationship("Diary", back_populates="user")

class Place(Base):
    __tablename__ = "place"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(128), nullable=False)
    type = Column(String(20), nullable=False)  # 'scenic', 'building', 'facility', 'junction'
    category = Column(String(64), nullable=False)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    parent_id = Column(Integer, ForeignKey("place.id"))
    heat = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    tags = Column(JSON, default=list)
    
    # Relationships
    parent = relationship("Place", remote_side=[id])
    children = relationship("Place")
    diaries = relationship("Diary", back_populates="place")
    
    # Edges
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
    
    # Relationships
    from_place = relationship("Place", foreign_keys=[from_id], back_populates="edges_from")
    to_place = relationship("Place", foreign_keys=[to_id], back_populates="edges_to")

class Diary(Base):
    __tablename__ = "diary"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    place_id = Column(Integer, ForeignKey("place.id"))
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    compressed_data = Column(Text)  # Changed from BLOB to TEXT for MySQL compatibility
    compress_map = Column(JSON)
    views = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    media_urls = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="diaries")
    place = relationship("Place", back_populates="diaries")

class Food(Base):
    __tablename__ = "food"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(128), nullable=False)
    place_id = Column(Integer, ForeignKey("place.id"), nullable=False)
    cuisine = Column(String(64), nullable=False)
    price_range = Column(String(20))  # '$', '$$', '$$$', '$$$$'
    rating = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    description = Column(Text)
    image_url = Column(String(500))
    tags = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    place = relationship("Place")
