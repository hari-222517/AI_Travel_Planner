from typing import TypedDict, List, Annotated
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
import os
import json
from dotenv import load_dotenv

load_dotenv()

# Define the state structure
class TravelPlannerState(TypedDict):
    destination: str
    num_days: int
    budget: float
    interests: List[str]
    itineraries: List[dict]
    hotels: List[dict]
    current_day: int
    total_spent: float
    travel_tips: str

# Initialize Groq LLM
llm = ChatGroq(
    temperature=0.7,
    model_name="llama-3.3-70b-versatile",
    groq_api_key=os.getenv("GROQ_API_KEY")
)

def research_destination(state: TravelPlannerState) -> TravelPlannerState:
    """Research the destination and gather information"""
    destination = state["destination"]
    interests = state["interests"]
    
    prompt = f"""You are a travel expert. Research {destination} and provide key information about:
    - Popular attractions related to these interests: {', '.join(interests)}
    - Best areas to stay
    - Average costs for activities
    - Local tips and recommendations
    
    Keep it concise and focused on practical information."""
    
    messages = [
        SystemMessage(content="You are an expert travel planner with deep knowledge of destinations worldwide."),
        HumanMessage(content=prompt)
    ]
    
    response = llm.invoke(messages)
    # Store research in state (we'll use it for context)
    state["research_context"] = response.content
    return state

def generate_daily_itinerary(state: TravelPlannerState) -> TravelPlannerState:
    """Generate the complete itinerary in a single call for better consistency and variety"""
    destination = state["destination"]
    num_days = state["num_days"]
    interests = state["interests"]
    budget = state["budget"]
    daily_budget = budget / num_days * 0.7
    
    prompt = f"""Create a complete {num_days}-day travel itinerary for {destination}.
    
    Interests: {', '.join(interests)}
    Budget for daily activities: ${daily_budget:.2f} per day.
    
    Provide a JSON response with this structure:
    {{
        "itinerary": [
            {{
                "day_number": 1,
                "title": "Day 1: [Catchy title]",
                "description": "Brief overview of the day",
                "activities": [
                    {{
                        "name": "Activity name",
                        "description": "Short description",
                        "time": "HH:MM AM - HH:MM PM",
                        "cost": 0.0,
                        "category": "one of the interests",
                        "location": "Address or specific spot"
                    }}
                ]
            }}
            // ... more days
        ]
    }}
    
    Rules:
    1. Include 4-6 activities per day.
    2. UNIQUE activities each day (don't repeat).
    3. Realistic timing and flow.
    4. Keep within the daily budget.
    5. RETURN ONLY VALID JSON. No markdown code blocks.
    6. Ensure the response is a single JSON object containing an "itinerary" list."""
    
    messages = [
        SystemMessage(content="You are a professional travel planner. You only output valid JSON."),
        HumanMessage(content=prompt)
    ]
    
    try:
        response = llm.invoke(messages)
        content = response.content.strip()
        
        # Clean markdown formatting if present
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        content = content.strip()
        
        data = json.loads(content)
        itineraries = data.get("itinerary", [])
        
        # Ensure day numbers are correct if LLM messed up
        for idx, day in enumerate(itineraries):
            day["day_number"] = idx + 1
            
        state["itineraries"] = itineraries
        print(f"✅ Successfully generated {len(itineraries)} day itinerary")
        
    except Exception as e:
        print(f"⚠️ Failed to generate full itinerary: {str(e)}")
        # Fallback
        state["itineraries"] = [{
            "day_number": 1,
            "title": f"Exploring {destination}",
            "description": "Enjoy the local sights and sounds",
            "activities": [{
                "name": "Morning Walk",
                "description": "Walk around the city center",
                "time": "09:00 AM - 11:00 AM",
                "cost": 0.0,
                "category": interests[0] if interests else "general",
                "location": destination
            }]
        }]
    
    return state

def recommend_hotels(state: TravelPlannerState) -> TravelPlannerState:
    """Recommend hotels based on budget and preferences"""
    destination = state["destination"]
    num_days = state["num_days"]
    budget = state["budget"]
    interests = state["interests"]
    
    # Calculate accommodation budget (30% of total)
    accommodation_budget = budget * 0.3
    price_per_night = accommodation_budget / num_days
    
    prompt = f"""Recommend 3 hotels in {destination} for a {num_days}-day stay.
    
    Budget per night: ${price_per_night:.2f}
    Traveler interests: {', '.join(interests)}
    
    Provide a JSON response with this structure:
    {{
        "hotels": [
            {{
                "name": "Hotel name",
                "description": "Brief description highlighting unique features",
                "location": "Neighborhood/area",
                "price_per_night": 0.0,
                "rating": 4.5,
                "amenities": ["WiFi", "Breakfast", "Pool", etc.]
            }}
        ]
    }}
    
    Include budget, mid-range, and premium options around the target price.
    IMPORTANT: Return ONLY the JSON object, no markdown formatting or code blocks."""
    
    messages = [
        SystemMessage(content="You are a hotel recommendation expert. Respond ONLY with valid JSON. Do not wrap the JSON in markdown code blocks."),
        HumanMessage(content=prompt)
    ]
    
    response = llm.invoke(messages)
    
    try:
        # Clean the response - remove markdown code blocks if present
        content = response.content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        hotels_data = json.loads(content)
        state["hotels"] = hotels_data.get("hotels", [])
        print(f"✅ Successfully generated {len(state['hotels'])} hotel recommendations")
    except json.JSONDecodeError as e:
        print(f"⚠️ JSON parsing failed for hotels: {e}")
        print(f"Response content: {response.content[:500]}")
        # Fallback hotels
        state["hotels"] = [
            {
                "name": f"Recommended Hotel in {destination}",
                "description": "Comfortable accommodation with great amenities",
                "location": "City Center",
                "price_per_night": price_per_night,
                "rating": 4.0,
                "amenities": ["WiFi", "Breakfast", "24/7 Reception"]
            }
        ]
    
    return state

def optimize_budget(state: TravelPlannerState) -> TravelPlannerState:
    """Ensure the total cost is within budget"""
    budget = state["budget"]
    
    # Calculate total activity costs
    total_activity_cost = 0
    for itinerary in state["itineraries"]:
        for activity in itinerary.get("activities", []):
            total_activity_cost += activity.get("cost", 0)
    
    # Calculate hotel costs
    num_days = state["num_days"]
    hotel_cost = 0
    if state["hotels"]:
        # Use the first recommended hotel
        hotel_cost = state["hotels"][0].get("price_per_night", 0) * num_days
    
    total_cost = total_activity_cost + hotel_cost
    state["total_spent"] = total_cost
    
    # If over budget, scale down activity costs
    if total_cost > budget:
        scale_factor = (budget - hotel_cost) / total_activity_cost if total_activity_cost > 0 else 1
        for itinerary in state["itineraries"]:
            for activity in itinerary.get("activities", []):
                activity["cost"] = round(activity.get("cost", 0) * scale_factor, 2)
        
        state["total_spent"] = budget
    
    return state

def generate_travel_tips(state: TravelPlannerState) -> TravelPlannerState:
    """Generate helpful travel tips and general instructions"""
    destination = state["destination"]
    num_days = state["num_days"]
    budget = state["budget"]
    interests = state["interests"]
    
    prompt = f"""Based on this {num_days}-day trip to {destination} with a budget of ${budget:.2f} and interests in {', '.join(interests)}, provide helpful travel tips and general instructions.

Include:
1. Best time to visit and weather considerations
2. Transportation tips (getting around, metro/bus passes, etc.)
3. Money and payment advice (currency, tipping, budgeting)
4. Safety and health tips
5. Cultural etiquette and local customs
6. Packing suggestions
7. Any destination-specific advice

Keep it practical, concise, and organized with clear sections. Write in a friendly, helpful tone."""
    
    messages = [
        SystemMessage(content="You are an experienced travel advisor providing practical tips."),
        HumanMessage(content=prompt)
    ]
    
    response = llm.invoke(messages)
    state["travel_tips"] = response.content
    print(f"✅ Generated travel tips and instructions")
    
    return state

# Build the LangGraph workflow
def create_travel_planner_graph():
    """Create the LangGraph state graph for travel planning"""
    workflow = StateGraph(TravelPlannerState)
    
    # Add nodes
    workflow.add_node("research", research_destination)
    workflow.add_node("generate_itinerary", generate_daily_itinerary)
    workflow.add_node("recommend_hotels", recommend_hotels)
    workflow.add_node("optimize_budget", optimize_budget)
    workflow.add_node("generate_tips", generate_travel_tips)
    
    # Define the flow
    workflow.set_entry_point("research")
    workflow.add_edge("research", "generate_itinerary")
    workflow.add_edge("generate_itinerary", "recommend_hotels")
    workflow.add_edge("recommend_hotels", "optimize_budget")
    workflow.add_edge("optimize_budget", "generate_tips")
    workflow.add_edge("generate_tips", END)
    
    return workflow.compile()

# Create the compiled graph
travel_planner_graph = create_travel_planner_graph()

async def generate_trip_plan(destination: str, num_days: int, budget: float, interests: List[str]) -> dict:
    """Main function to generate a complete trip plan"""
    initial_state = {
        "destination": destination,
        "num_days": num_days,
        "budget": budget,
        "interests": interests,
        "itineraries": [],
        "hotels": [],
        "current_day": 0,
        "total_spent": 0.0,
        "travel_tips": ""
    }
    
    # Run the graph
    final_state = await travel_planner_graph.ainvoke(initial_state)
    
    return {
        "itineraries": final_state["itineraries"],
        "hotels": final_state["hotels"],
        "total_spent": final_state.get("total_spent", 0.0),
        "travel_tips": final_state.get("travel_tips", "")
    }
