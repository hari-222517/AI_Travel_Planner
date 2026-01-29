import axios from 'axios';
import { Hotel, ItineraryDay, Trip, TripRequest } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const tripApi = {
    // Generate new itinerary
    generateItinerary: async (request: TripRequest): Promise<Trip> => {
        const response = await api.post<Trip>('/api/generate-itinerary', request);
        return response.data;
    },

    // Get all trips
    getAllTrips: async (): Promise<Trip[]> => {
        const response = await api.get<Trip[]>('/api/itineraries');
        return response.data;
    },

    // Get single trip
    getTrip: async (id: number): Promise<Trip> => {
        const response = await api.get<Trip>(`/api/itineraries/${id}`);
        return response.data;
    },

    // Update trip
    updateTrip: async (
        id: number,
        data: { itineraries?: ItineraryDay[]; hotels?: Hotel[] }
    ): Promise<Trip> => {
        const response = await api.put<Trip>(`/api/itineraries/${id}`, data);
        return response.data;
    },

    // Delete trip
    deleteTrip: async (id: number): Promise<void> => {
        await api.delete(`/api/itineraries/${id}`);
    },

    // Export to PDF
    exportPDF: async (id: number): Promise<Blob> => {
        const response = await api.get(`/api/export-pdf/${id}`, {
            responseType: 'blob',
        });
        return response.data;
    },
};

export default api;
