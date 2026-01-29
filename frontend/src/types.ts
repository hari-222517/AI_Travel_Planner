export interface Activity {
    id?: number;
    name: string;
    description?: string;
    time: string;
    cost: number;
    category?: string;
    location?: string;
}

export interface ItineraryDay {
    id?: number;
    day_number: number;
    title: string;
    description?: string;
    activities: Activity[];
}

export interface Hotel {
    id?: number;
    name: string;
    description?: string;
    location: string;
    price_per_night: number;
    rating?: number;
    amenities: string[];
}

export interface Trip {
    id: number;
    destination: string;
    num_days: number;
    budget: number;
    interests: string[];
    travel_tips?: string;
    created_at: string;
    itineraries: ItineraryDay[];
    hotels: Hotel[];
}

export interface TripRequest {
    destination: string;
    num_days: number;
    budget: number;
    interests: string[];
}
