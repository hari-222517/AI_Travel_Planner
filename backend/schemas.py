from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class TripRequest(BaseModel):
    destination: str = Field(..., min_length=1)
    num_days: int = Field(..., ge=1, le=30)
    budget: float = Field(..., gt=0)
    interests: List[str] = Field(..., min_items=1)

class ActivitySchema(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    time: str
    cost: float
    category: Optional[str] = None
    location: Optional[str] = None
    
    class Config:
        from_attributes = True

class ItineraryDaySchema(BaseModel):
    id: Optional[int] = None
    day_number: int
    title: str
    description: Optional[str] = None
    activities: List[ActivitySchema] = []
    
    class Config:
        from_attributes = True

class HotelSchema(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    location: str
    price_per_night: float
    rating: Optional[float] = None
    amenities: List[str] = []
    
    class Config:
        from_attributes = True

class TripResponse(BaseModel):
    id: int
    destination: str
    num_days: int
    budget: float
    interests: List[str]
    travel_tips: Optional[str] = None
    created_at: datetime
    itineraries: List[ItineraryDaySchema] = []
    hotels: List[HotelSchema] = []
    
    class Config:
        from_attributes = True

class ItineraryUpdateRequest(BaseModel):
    itineraries: Optional[List[ItineraryDaySchema]] = None
    hotels: Optional[List[HotelSchema]] = None
