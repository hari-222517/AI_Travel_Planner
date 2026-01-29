import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Calendar, DollarSign, MapPin, Trash2, Eye, Download } from 'lucide-react';
import { tripApi } from '../services/api';
import { Trip } from '../types';
import LoadingSpinner from './LoadingSpinner';
import './TripsList.css';

const TripsList: React.FC = () => {
    const navigate = useNavigate();
    const [trips, setTrips] = useState<Trip[]>([]);
    const [isLoading, setIsLoading] = useState(false);

    const fetchTrips = async () => {
        setIsLoading(true);
        try {
            const data = await tripApi.getAllTrips();
            setTrips(data);
        } catch (error) {
            console.error('Error fetching trips:', error);
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        fetchTrips();
    }, []);

    const handleDelete = async (id: number) => {
        try {
            await tripApi.deleteTrip(id);
            setTrips(prev => prev.filter(t => t.id !== id));
        } catch (error) {
            console.error('Error deleting trip:', error);
        }
    };

    const handleExportPDF = async (trip: Trip) => {
        try {
            const blob = await tripApi.exportPDF(trip.id);
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `trip_${trip.destination.replace(/\s+/g, '_')}_${trip.id}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } catch (error) {
            console.error('Error exporting PDF:', error);
        }
    };

    if (isLoading) {
        return <LoadingSpinner />;
    }

    return (
        <div className="trips-list-container">
            <div className="trips-list-header">
                <h1>Saved Trips</h1>
                <p>Browse, open, export, or delete your previously generated itineraries</p>
            </div>

            {trips.length === 0 ? (
                <div className="card trips-empty">
                    <p>No saved trips yet.</p>
                    <button className="btn btn-primary" onClick={() => navigate('/')}>Create a Trip</button>
                </div>
            ) : (
                <div className="trips-grid">
                    {trips.map((trip) => (
                        <div key={trip.id} className="card trip-card">
                            <div className="trip-card-title">
                                <MapPin size={18} />
                                <h3>{trip.destination}</h3>
                            </div>

                            <div className="trip-card-meta">
                                <span><Calendar size={14} /> {trip.num_days} days</span>
                                <span><DollarSign size={14} /> ${trip.budget.toLocaleString()}</span>
                            </div>

                            <div className="trip-card-interests">
                                {trip.interests.slice(0, 4).map((interest) => (
                                    <span key={interest} className="trip-card-tag">{interest}</span>
                                ))}
                                {trip.interests.length > 4 && (
                                    <span className="trip-card-tag">+{trip.interests.length - 4}</span>
                                )}
                            </div>

                            <div className="trip-card-actions">
                                <button className="btn btn-secondary" onClick={() => navigate(`/itinerary/${trip.id}`)}>
                                    <Eye size={18} />
                                    View
                                </button>

                                <button className="btn btn-secondary" onClick={() => handleExportPDF(trip)}>
                                    <Download size={18} />
                                    PDF
                                </button>

                                <button className="btn btn-secondary danger" onClick={() => handleDelete(trip.id)}>
                                    <Trash2 size={18} />
                                    Delete
                                </button>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default TripsList;
