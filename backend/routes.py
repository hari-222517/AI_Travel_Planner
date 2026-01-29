from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List
import models
import schemas
from database import get_db
from ai_engine import generate_trip_plan
from pdf_generator import generate_itinerary_pdf

router = APIRouter(prefix="/api", tags=["trips"])

@router.post("/generate-itinerary", response_model=schemas.TripResponse)
async def generate_itinerary(request: schemas.TripRequest, db: Session = Depends(get_db)):
    """Generate a new trip itinerary using AI"""
    try:
        # Generate itinerary using LangGraph
        ai_result = await generate_trip_plan(
            destination=request.destination,
            num_days=request.num_days,
            budget=request.budget,
            interests=request.interests
        )
        
        # Create trip in database
        trip = models.Trip(
            destination=request.destination,
            num_days=request.num_days,
            budget=request.budget,
            interests=request.interests,
            travel_tips=ai_result.get("travel_tips", "")
        )
        db.add(trip)
        db.flush()  # Get trip ID
        
        # Add itineraries
        for itinerary_data in ai_result["itineraries"]:
            itinerary = models.Itinerary(
                trip_id=trip.id,
                day_number=itinerary_data["day_number"],
                title=itinerary_data["title"],
                description=itinerary_data.get("description", "")
            )
            db.add(itinerary)
            db.flush()  # Get itinerary ID
            
            # Add activities
            for activity_data in itinerary_data.get("activities", []):
                activity = models.Activity(
                    itinerary_id=itinerary.id,
                    name=activity_data["name"],
                    description=activity_data.get("description", ""),
                    time=activity_data["time"],
                    cost=activity_data.get("cost", 0.0),
                    category=activity_data.get("category", ""),
                    location=activity_data.get("location", "")
                )
                db.add(activity)
        
        # Add hotels
        for hotel_data in ai_result["hotels"]:
            hotel = models.Hotel(
                trip_id=trip.id,
                name=hotel_data["name"],
                description=hotel_data.get("description", ""),
                location=hotel_data.get("location", ""),
                price_per_night=hotel_data["price_per_night"],
                rating=hotel_data.get("rating"),
                amenities=hotel_data.get("amenities", [])
            )
            db.add(hotel)
        
        db.commit()
        db.refresh(trip)
        
        return trip
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to generate itinerary: {str(e)}")

@router.get("/itineraries/{trip_id}", response_model=schemas.TripResponse)
def get_itinerary(trip_id: int, db: Session = Depends(get_db)):
    """Get a specific trip itinerary"""
    trip = db.query(models.Trip).filter(models.Trip.id == trip_id).first()
    
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    
    return trip

@router.get("/itineraries", response_model=List[schemas.TripResponse])
def get_all_itineraries(db: Session = Depends(get_db)):
    """Get all saved trip itineraries"""
    trips = db.query(models.Trip).order_by(models.Trip.created_at.desc()).all()
    return trips

@router.put("/itineraries/{trip_id}", response_model=schemas.TripResponse)
def update_itinerary(trip_id: int, update_data: schemas.ItineraryUpdateRequest, db: Session = Depends(get_db)):
    """Update an existing trip itinerary"""
    trip = db.query(models.Trip).filter(models.Trip.id == trip_id).first()
    
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    
    try:
        # Update itineraries if provided
        if update_data.itineraries is not None:
            # Delete existing itineraries and activities
            for itinerary in trip.itineraries:
                db.delete(itinerary)
            
            # Add new itineraries
            for itinerary_data in update_data.itineraries:
                itinerary = models.Itinerary(
                    trip_id=trip.id,
                    day_number=itinerary_data.day_number,
                    title=itinerary_data.title,
                    description=itinerary_data.description
                )
                db.add(itinerary)
                db.flush()
                
                # Add activities
                for activity_data in itinerary_data.activities:
                    activity = models.Activity(
                        itinerary_id=itinerary.id,
                        name=activity_data.name,
                        description=activity_data.description,
                        time=activity_data.time,
                        cost=activity_data.cost,
                        category=activity_data.category,
                        location=activity_data.location
                    )
                    db.add(activity)
        
        # Update hotels if provided
        if update_data.hotels is not None:
            # Delete existing hotels
            for hotel in trip.hotels:
                db.delete(hotel)
            
            # Add new hotels
            for hotel_data in update_data.hotels:
                hotel = models.Hotel(
                    trip_id=trip.id,
                    name=hotel_data.name,
                    description=hotel_data.description,
                    location=hotel_data.location,
                    price_per_night=hotel_data.price_per_night,
                    rating=hotel_data.rating,
                    amenities=hotel_data.amenities
                )
                db.add(hotel)
        
        db.commit()
        db.refresh(trip)
        
        return trip
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update itinerary: {str(e)}")

@router.delete("/itineraries/{trip_id}")
def delete_itinerary(trip_id: int, db: Session = Depends(get_db)):
    """Delete a trip itinerary"""
    trip = db.query(models.Trip).filter(models.Trip.id == trip_id).first()
    
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    
    db.delete(trip)
    db.commit()
    
    return {"message": "Trip deleted successfully"}

@router.get("/export-pdf/{trip_id}")
def export_pdf(trip_id: int, db: Session = Depends(get_db)):
    """Export trip itinerary as PDF"""
    trip = db.query(models.Trip).filter(models.Trip.id == trip_id).first()
    
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    
    try:
        pdf_buffer = generate_itinerary_pdf(trip)
        
        return Response(
            content=pdf_buffer.getvalue(),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=trip_{trip.destination.replace(' ', '_')}_{trip_id}.pdf"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")
