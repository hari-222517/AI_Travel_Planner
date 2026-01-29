import asyncio
import sys
sys.path.insert(0, 'P:\\smart travel planner\\backend')

from ai_engine import generate_trip_plan

async def test():
    print("Testing AI generation...")
    result = await generate_trip_plan(
        destination="Paris",
        num_days=3,
        budget=1500,
        interests=["culture", "food"]
    )
    
    print("\n=== RESULT ===")
    print(f"Number of itineraries: {len(result['itineraries'])}")
    print(f"Number of hotels: {len(result['hotels'])}")
    
    if result['itineraries']:
        print("\n=== FIRST DAY ===")
        day1 = result['itineraries'][0]
        print(f"Title: {day1.get('title')}")
        print(f"Activities: {len(day1.get('activities', []))}")
        if day1.get('activities'):
            print(f"First activity: {day1['activities'][0].get('name')}")
    
    if result['hotels']:
        print("\n=== FIRST HOTEL ===")
        hotel1 = result['hotels'][0]
        print(f"Name: {hotel1.get('name')}")
        print(f"Location: {hotel1.get('location')}")

asyncio.run(test())
