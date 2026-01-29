import { create } from 'zustand';
import { Trip } from '../types';

interface TripStore {
    trips: Trip[];
    currentTrip: Trip | null;
    isLoading: boolean;
    error: string | null;

    setTrips: (trips: Trip[]) => void;
    setCurrentTrip: (trip: Trip | null) => void;
    setLoading: (loading: boolean) => void;
    setError: (error: string | null) => void;
    addTrip: (trip: Trip) => void;
    removeTrip: (id: number) => void;
    updateTrip: (id: number, trip: Trip) => void;
}

export const useTripStore = create<TripStore>((set) => ({
    trips: [],
    currentTrip: null,
    isLoading: false,
    error: null,

    setTrips: (trips) => set({ trips }),
    setCurrentTrip: (trip) => set({ currentTrip: trip }),
    setLoading: (loading) => set({ isLoading: loading }),
    setError: (error) => set({ error }),

    addTrip: (trip) => set((state) => ({
        trips: [trip, ...state.trips]
    })),

    removeTrip: (id) => set((state) => ({
        trips: state.trips.filter(t => t.id !== id)
    })),

    updateTrip: (id, trip) => set((state) => ({
        trips: state.trips.map(t => t.id === id ? trip : t),
        currentTrip: state.currentTrip?.id === id ? trip : state.currentTrip
    })),
}));
