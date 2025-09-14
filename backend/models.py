from sqlalchemy import Column,String,Integer,Text,ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True,index=True)
    username=Column(String,unique=True,index=True)
    hashed_password=Column(String)
    campaigns=relationship("Campaign",back_populates="owner")

class Compaign(Base):
    __tablename__="campaigns"
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String,index=True,nullable=True)
    description=Column(Text,nullable=True)
    owner_id=Column(Integer,ForeignKey("users.id"))
    owner=relationship("User",back_populates="campaigns")
    npcs = relationship("NPC", back_populates="campaign", cascade="all, delete-orphan")
    locations = relationship("Location", back_populates="campaign", cascade="all, delete-orphan")
    lores = relationship("Lore", back_populates="campaign", cascade="all, delete-orphan")

class NPC(Base):
    __tablename__="npcs"
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String,index=True)
    description=Column(Text)
    personality=Column(Text)
    campaign_id=Column(Integer,ForeignKey("campaigns.id"))
    campaign=relationship("Campaign",back_populates="npcs")

class Location(Base):
    __tablename__ = "locations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(Text)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"))
    campaign = relationship("Campaign", back_populates="locations")

class Lore(Base):
    __tablename__ = "lores"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    content = Column(Text)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"))
    campaign = relationship("Campaign", back_populates="lores")