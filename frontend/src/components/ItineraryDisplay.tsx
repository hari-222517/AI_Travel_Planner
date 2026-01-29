import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Download, Edit2, Save, X, MapPin, DollarSign, Calendar, Star, ChevronDown, ChevronUp } from 'lucide-react';
import { tripApi } from '../services/api';
import { useTripStore } from '../store/store';
import { Trip } from '../types';
import LoadingSpinner from './LoadingSpinner';
import './ItineraryDisplay.css';

const ItineraryDisplay: React.FC = () => {
    const { id } = useParams<{ id: string }>();
    const navigate = useNavigate();
    const { setCurrentTrip, setLoading, isLoading, updateTrip } = useTripStore();
    const [isEditing, setIsEditing] = useState(false);
    const [expandedDays, setExpandedDays] = useState<number[]>([]);
    const [trip, setTrip] = useState<Trip | null>(null);
    const [editedTrip, setEditedTrip] = useState<Trip | null>(null);

    useEffect(() => {
        const fetchTrip = async () => {
            if (!id) return;

            setLoading(true);
            try {
                const tripData = await tripApi.getTrip(parseInt(id));
                setTrip(tripData);
                setEditedTrip(tripData);
                setCurrentTrip(tripData);
                // Expand first day by default
                setExpandedDays([1]);
            } catch (error) {
                console.error('Error fetching trip:', error);
                navigate('/');
            } finally {
                setLoading(false);
            }
        };

        fetchTrip();
    }, [id]);

    const startEditing = () => {
        if (!trip) return;
        setEditedTrip(JSON.parse(JSON.stringify(trip)) as Trip);
        setIsEditing(true);
    };

    const cancelEditing = () => {
        if (!trip) return;
        setEditedTrip(trip);
        setIsEditing(false);
    };

    const saveEdits = async () => {
        if (!trip || !editedTrip) return;

        setLoading(true);
        try {
            const updated = await tripApi.updateTrip(trip.id, {
                itineraries: editedTrip.itineraries,
                hotels: editedTrip.hotels,
            });
            setTrip(updated);
            setEditedTrip(updated);
            setCurrentTrip(updated);
            updateTrip(updated.id, updated);
            setIsEditing(false);
        } catch (error) {
            console.error('Error saving trip:', error);
        } finally {
            setLoading(false);
        }
    };

    const toggleDay = (dayNumber: number) => {
        setExpandedDays(prev =>
            prev.includes(dayNumber)
                ? prev.filter(d => d !== dayNumber)
                : [...prev, dayNumber]
        );
    };

    const handleExportPDF = async () => {
        if (!trip) return;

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

    if (isLoading || !trip) {
        return <LoadingSpinner />;
    }

    const viewTrip = isEditing ? editedTrip : trip;
    if (!viewTrip) {
        return <LoadingSpinner />;
    }

    const totalActivitiesCost = viewTrip.itineraries.reduce(
        (sum, itinerary) => sum + itinerary.activities.reduce((s, a) => s + a.cost, 0),
        0
    );

    const totalHotelCost = viewTrip.hotels.length > 0
        ? viewTrip.hotels[0].price_per_night * viewTrip.num_days
        : 0;

    const totalCost = totalActivitiesCost + totalHotelCost;

    return (
        <div className="itinerary-container">
            {/* Header */}
            <div className="itinerary-header">
                <div className="header-content">
                    <div className="header-title">
                        <MapPin size={32} className="header-icon" />
                        <div>
                            <h1>{viewTrip.destination}</h1>
                            <div className="trip-meta">
                                <span><Calendar size={16} /> {viewTrip.num_days} Days</span>
                                <span><DollarSign size={16} /> ${viewTrip.budget.toLocaleString()} Budget</span>
                            </div>
                        </div>
                    </div>

                    <div className="header-actions">
                        <button onClick={handleExportPDF} className="btn btn-secondary">
                            <Download size={20} />
                            Export PDF
                        </button>

                        {!isEditing ? (
                            <button onClick={startEditing} className="btn btn-secondary">
                                <Edit2 size={20} />
                                Edit
                            </button>
                        ) : (
                            <>
                                <button onClick={saveEdits} className="btn btn-primary">
                                    <Save size={20} />
                                    Save
                                </button>
                                <button onClick={cancelEditing} className="btn btn-secondary">
                                    <X size={20} />
                                    Cancel
                                </button>
                            </>
                        )}
                    </div>
                </div>

                {/* Interests Tags */}
                <div className="interests-tags">
                    {viewTrip.interests.map((interest) => (
                        <span key={interest} className="interest-tag">
                            {interest}
                        </span>
                    ))}
                </div>
            </div>

            {/* Hotels Section */}
            {viewTrip.hotels.length > 0 && (
                <div className="hotels-section">
                    <h2>Recommended Accommodations</h2>
                    <div className="hotels-grid">
                        {viewTrip.hotels.map((hotel, hotelIndex) => (
                            <div key={hotel.id ?? hotelIndex} className="hotel-card card">
                                <div className="hotel-header">
                                    {isEditing ? (
                                        <input
                                            className="edit-input"
                                            value={hotel.name}
                                            onChange={(e) => {
                                                setEditedTrip((prev) => {
                                                    if (!prev) return prev;
                                                    const hotels = [...prev.hotels];
                                                    hotels[hotelIndex] = { ...hotels[hotelIndex], name: e.target.value };
                                                    return { ...prev, hotels };
                                                });
                                            }}
                                        />
                                    ) : (
                                        <h3>{hotel.name}</h3>
                                    )}
                                    {hotel.rating && (
                                        <div className="hotel-rating">
                                            <Star size={16} fill="currentColor" />
                                            {hotel.rating}
                                        </div>
                                    )}
                                </div>
                                {isEditing ? (
                                    <>
                                        <input
                                            className="edit-input"
                                            value={hotel.location}
                                            onChange={(e) => {
                                                setEditedTrip((prev) => {
                                                    if (!prev) return prev;
                                                    const hotels = [...prev.hotels];
                                                    hotels[hotelIndex] = { ...hotels[hotelIndex], location: e.target.value };
                                                    return { ...prev, hotels };
                                                });
                                            }}
                                        />
                                        <textarea
                                            className="edit-textarea"
                                            value={hotel.description || ''}
                                            onChange={(e) => {
                                                setEditedTrip((prev) => {
                                                    if (!prev) return prev;
                                                    const hotels = [...prev.hotels];
                                                    hotels[hotelIndex] = { ...hotels[hotelIndex], description: e.target.value };
                                                    return { ...prev, hotels };
                                                });
                                            }}
                                        />
                                    </>
                                ) : (
                                    <>
                                        <p className="hotel-location">
                                            <MapPin size={14} />
                                            {hotel.location}
                                        </p>
                                        <p className="hotel-description">{hotel.description}</p>
                                    </>
                                )}
                                <div className="hotel-amenities">
                                    {hotel.amenities.map((amenity, idx) => (
                                        <span key={idx} className="amenity-tag">{amenity}</span>
                                    ))}
                                </div>
                                <div className="hotel-price">
                                    ${hotel.price_per_night.toFixed(2)} <span>/ night</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Itinerary Section */}
            <div className="itinerary-section">
                <h2>Daily Itinerary</h2>
                <div className="itinerary-days">
                    {viewTrip.itineraries
                        .sort((a, b) => a.day_number - b.day_number)
                        .map((itinerary, itineraryIndex) => (
                            <div key={itinerary.id ?? itineraryIndex} className="day-card card">
                                <div
                                    className="day-header"
                                    onClick={() => toggleDay(itinerary.day_number)}
                                >
                                    <div className="day-title">
                                        <span className="day-number">Day {itinerary.day_number}</span>
                                        {isEditing ? (
                                            <input
                                                className="edit-input"
                                                value={itinerary.title}
                                                onClick={(e) => e.stopPropagation()}
                                                onChange={(e) => {
                                                    setEditedTrip((prev) => {
                                                        if (!prev) return prev;
                                                        const itineraries = [...prev.itineraries];
                                                        itineraries[itineraryIndex] = { ...itineraries[itineraryIndex], title: e.target.value };
                                                        return { ...prev, itineraries };
                                                    });
                                                }}
                                            />
                                        ) : (
                                            <h3>{itinerary.title}</h3>
                                        )}
                                    </div>
                                    {expandedDays.includes(itinerary.day_number) ? (
                                        <ChevronUp size={24} />
                                    ) : (
                                        <ChevronDown size={24} />
                                    )}
                                </div>

                                {expandedDays.includes(itinerary.day_number) && (
                                    <div className="day-content">
                                        {isEditing ? (
                                            <textarea
                                                className="edit-textarea"
                                                value={itinerary.description || ''}
                                                onChange={(e) => {
                                                    setEditedTrip((prev) => {
                                                        if (!prev) return prev;
                                                        const itineraries = [...prev.itineraries];
                                                        itineraries[itineraryIndex] = { ...itineraries[itineraryIndex], description: e.target.value };
                                                        return { ...prev, itineraries };
                                                    });
                                                }}
                                            />
                                        ) : (
                                            itinerary.description && (
                                                <p className="day-description">{itinerary.description}</p>
                                            )
                                        )}

                                        <div className="activities-list">
                                            {itinerary.activities.map((activity, activityIndex) => (
                                                <div key={activity.id ?? activityIndex} className="activity-card">
                                                    <div className="activity-time">
                                                        {isEditing ? (
                                                            <input
                                                                className="edit-input"
                                                                value={activity.time}
                                                                onChange={(e) => {
                                                                    setEditedTrip((prev) => {
                                                                        if (!prev) return prev;
                                                                        const itineraries = [...prev.itineraries];
                                                                        const day = itineraries[itineraryIndex];
                                                                        const activities = [...day.activities];
                                                                        activities[activityIndex] = { ...activities[activityIndex], time: e.target.value };
                                                                        itineraries[itineraryIndex] = { ...day, activities };
                                                                        return { ...prev, itineraries };
                                                                    });
                                                                }}
                                                            />
                                                        ) : (
                                                            activity.time
                                                        )}
                                                    </div>
                                                    <div className="activity-details">
                                                        {isEditing ? (
                                                            <>
                                                                <input
                                                                    className="edit-input"
                                                                    value={activity.name}
                                                                    onChange={(e) => {
                                                                        setEditedTrip((prev) => {
                                                                            if (!prev) return prev;
                                                                            const itineraries = [...prev.itineraries];
                                                                            const day = itineraries[itineraryIndex];
                                                                            const activities = [...day.activities];
                                                                            activities[activityIndex] = { ...activities[activityIndex], name: e.target.value };
                                                                            itineraries[itineraryIndex] = { ...day, activities };
                                                                            return { ...prev, itineraries };
                                                                        });
                                                                    }}
                                                                />
                                                                <textarea
                                                                    className="edit-textarea"
                                                                    value={activity.description || ''}
                                                                    onChange={(e) => {
                                                                        setEditedTrip((prev) => {
                                                                            if (!prev) return prev;
                                                                            const itineraries = [...prev.itineraries];
                                                                            const day = itineraries[itineraryIndex];
                                                                            const activities = [...day.activities];
                                                                            activities[activityIndex] = { ...activities[activityIndex], description: e.target.value };
                                                                            itineraries[itineraryIndex] = { ...day, activities };
                                                                            return { ...prev, itineraries };
                                                                        });
                                                                    }}
                                                                />
                                                                <input
                                                                    className="edit-input"
                                                                    value={activity.location || ''}
                                                                    onChange={(e) => {
                                                                        setEditedTrip((prev) => {
                                                                            if (!prev) return prev;
                                                                            const itineraries = [...prev.itineraries];
                                                                            const day = itineraries[itineraryIndex];
                                                                            const activities = [...day.activities];
                                                                            activities[activityIndex] = { ...activities[activityIndex], location: e.target.value };
                                                                            itineraries[itineraryIndex] = { ...day, activities };
                                                                            return { ...prev, itineraries };
                                                                        });
                                                                    }}
                                                                />
                                                            </>
                                                        ) : (
                                                            <>
                                                                <h4>{activity.name}</h4>
                                                                {activity.description && (
                                                                    <p>{activity.description}</p>
                                                                )}
                                                                {activity.location && (
                                                                    <div className="activity-location">
                                                                        <MapPin size={14} />
                                                                        {activity.location}
                                                                    </div>
                                                                )}
                                                            </>
                                                        )}
                                                    </div>
                                                    <div className="activity-cost">
                                                        {isEditing ? (
                                                            <input
                                                                className="edit-input edit-cost"
                                                                type="number"
                                                                value={activity.cost}
                                                                onChange={(e) => {
                                                                    const value = Number(e.target.value);
                                                                    setEditedTrip((prev) => {
                                                                        if (!prev) return prev;
                                                                        const itineraries = [...prev.itineraries];
                                                                        const day = itineraries[itineraryIndex];
                                                                        const activities = [...day.activities];
                                                                        activities[activityIndex] = { ...activities[activityIndex], cost: Number.isFinite(value) ? value : 0 };
                                                                        itineraries[itineraryIndex] = { ...day, activities };
                                                                        return { ...prev, itineraries };
                                                                    });
                                                                }}
                                                            />
                                                        ) : (
                                                            <>${activity.cost.toFixed(2)}</>
                                                        )}
                                                    </div>
                                                </div>
                                            ))}
                                        </div>

                                        <div className="day-total">
                                            Day Total: ${itinerary.activities.reduce((sum, a) => sum + a.cost, 0).toFixed(2)}
                                        </div>
                                    </div>
                                )}
                            </div>
                        ))}
                </div>
            </div>

            {/* Budget Summary */}
            <div className="budget-summary card">
                <h2>Budget Summary</h2>
                <div className="budget-breakdown">
                    <div className="budget-item">
                        <span>Activities</span>
                        <span>${totalActivitiesCost.toFixed(2)}</span>
                    </div>
                    <div className="budget-item">
                        <span>Accommodation</span>
                        <span>${totalHotelCost.toFixed(2)}</span>
                    </div>
                    <div className="budget-item total">
                        <span>Total</span>
                        <span>${totalCost.toFixed(2)}</span>
                    </div>
                    <div className="budget-item remaining">
                        <span>Remaining</span>
                        <span className={viewTrip.budget - totalCost >= 0 ? 'positive' : 'negative'}>
                            ${(viewTrip.budget - totalCost).toFixed(2)}
                        </span>
                    </div>
                </div>
                {/* Travel Tips & Instructions */}
                {viewTrip.travel_tips && (
                    <div className="travel-tips-section card">
                        <h2>Travel Tips & Instructions</h2>
                        <div className="tips-content">
                            {viewTrip.travel_tips.split('\n').map((line, index) => {
                                if (line.startsWith('###')) {
                                    return <h4 key={index}>{line.replace('###', '').trim()}</h4>;
                                } else if (line.startsWith('##')) {
                                    return <h3 key={index}>{line.replace('##', '').trim()}</h3>;
                                } else if (line.startsWith('#')) {
                                    return <h2 key={index}>{line.replace('#', '').trim()}</h2>;
                                } else if (line.trim().startsWith('*') || line.trim().startsWith('-')) {
                                    return <li key={index} className="tip-list-item">{line.trim().substring(1).trim()}</li>;
                                } else if (line.trim() === '') {
                                    return <br key={index} />;
                                }
                                return <p key={index}>{line}</p>;
                            })}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default ItineraryDisplay;
