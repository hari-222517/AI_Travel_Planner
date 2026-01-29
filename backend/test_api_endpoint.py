import requests
import json

def test_api():
    url = "http://localhost:8000/api/generate-itinerary"
    data = {
        "destination": "London",
        "num_days": 2,
        "budget": 1000.0,
        "interests": ["culture", "food"]
    }
    
    print(f"Sending request to {url}...")
    try:
        response = requests.post(url, json=data, timeout=60)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Success!")
            res = response.json()
            print(f"Destination: {res['destination']}")
            for day in res['itineraries']:
                print(f"Day {day['day_number']}: {day['title']}")
                for act in day['activities']:
                    print(f"  - {act['name']} at {act['location']}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Connection error: {e}")

if __name__ == "__main__":
    test_api()
