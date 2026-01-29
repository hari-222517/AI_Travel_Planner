from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Trip(Base):
    __tablename__ = "trips"
    
    id = Column(Integer, primary_key=True, index=True)
    destination = Column(String, nullable=False)
    num_days = Column(Integer, nullable=False)
    budget = Column(Float, nullable=False)
    interests = Column(JSON, nullable=False)  # List of interests
    travel_tips = Column(Text)  # General travel tips and instructions
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    itineraries = relationship("Itinerary", back_populates="trip", cascade="all, delete-orphan")
    hotels = relationship("Hotel", back_populates="trip", cascade="all, delete-orphan")

class Itinerary(Base):
    __tablename__ = "itineraries"
    
    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)
    day_number = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    
    # Relationships
    trip = relationship("Trip", back_populates="itineraries")
    activities = relationship("Activity", back_populates="itinerary", cascade="all, delete-orphan")

class Activity(Base):
    __tablename__ = "activities"
    
    id = Column(Integer, primary_key=True, index=True)
    itinerary_id = Column(Integer, ForeignKey("itineraries.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    time = Column(String)  # e.g., "09:00 AM - 11:00 AM"
    cost = Column(Float, default=0.0)
    category = Column(String)  # e.g., "culture", "food", "adventure"
    location = Column(String)
    
    # Relationships
    itinerary = relationship("Itinerary", back_populates="activities")

class Hotel(Base):
    __tablename__ = "hotels"
    
    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    location = Column(String)
    price_per_night = Column(Float, nullable=False)
    rating = Column(Float)
    amenities = Column(JSON)  # List of amenities
    
    # Relationships
    trip = relationship("Trip", back_populates="hotels")
