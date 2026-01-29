import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { useNavigate } from 'react-router-dom';
import { MapPin, Calendar, DollarSign, Heart, Loader2 } from 'lucide-react';
import { tripApi } from '../services/api';
import { useTripStore } from '../store/store';
import { TripRequest } from '../types';
import './TripForm.css';

const INTERESTS = [
    { value: 'adventure', label: 'Adventure', icon: '🏔️' },
    { value: 'culture', label: 'Culture', icon: '🏛️' },
    { value: 'food', label: 'Food', icon: '🍜' },
    { value: 'nature', label: 'Nature', icon: '🌿' },
    { value: 'shopping', label: 'Shopping', icon: '🛍️' },
    { value: 'nightlife', label: 'Nightlife', icon: '🎉' },
    { value: 'relaxation', label: 'Relaxation', icon: '🧘' },
    { value: 'history', label: 'History', icon: '📚' },
];

const TripForm: React.FC = () => {
    const { register, handleSubmit, formState: { errors }, watch } = useForm<TripRequest>({
        defaultValues: {
            num_days: 5,
            budget: 1000,
            destination: '',
        }
    });
    const [selectedInterests, setSelectedInterests] = useState<string[]>([]);
    const [isGenerating, setIsGenerating] = useState(false);
    const navigate = useNavigate();
    const { addTrip, setCurrentTrip, setError } = useTripStore();

    const budgetValue = watch('budget');

    const toggleInterest = (interest: string) => {
        setSelectedInterests(prev =>
            prev.includes(interest)
                ? prev.filter(i => i !== interest)
                : [...prev, interest]
        );
    };

    const onSubmit = async (data: TripRequest) => {
        if (selectedInterests.length === 0) {
            setError('Please select at least one interest');
            return;
        }

        setIsGenerating(true);
        setError(null);

        try {
            const tripData = {
                ...data,
                interests: selectedInterests,
            };

            const trip = await tripApi.generateItinerary(tripData);
            addTrip(trip);
            setCurrentTrip(trip);
            navigate(`/itinerary/${trip.id}`);
        } catch (error: any) {
            console.error('Error generating itinerary:', error);
            setError(error.response?.data?.detail || 'Failed to generate itinerary. Please try again.');
        } finally {
            setIsGenerating(false);
        }
    };

    return (
        <div className="trip-form-container">
            <div className="trip-form-header">
                <h1>Plan Your Dream Trip</h1>
                <p>Tell us about your travel preferences and let AI create the perfect itinerary</p>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="trip-form">
                {/* Destination */}
                <div className="form-group">
                    <label htmlFor="destination">
                        <MapPin size={16} />
                        Destination
                    </label>
                    <input
                        id="destination"
                        type="text"
                        placeholder="e.g., Paris, Tokyo, New York"
                        {...register('destination', { required: 'Destination is required' })}
                    />
                    {errors.destination && (
                        <span className="error-message">{errors.destination.message}</span>
                    )}
                </div>

                {/* Number of Days */}
                <div className="form-group">
                    <label htmlFor="num_days">
                        <Calendar size={16} />
                        Number of Days
                    </label>
                    <input
                        id="num_days"
                        type="number"
                        min="1"
                        max="30"
                        placeholder="e.g., 5"
                        onWheel={(e) => e.currentTarget.blur()}
                        {...register('num_days', {
                            required: 'Number of days is required',
                            min: { value: 1, message: 'Minimum 1 day' },
                            max: { value: 30, message: 'Maximum 30 days' },
                            valueAsNumber: true,
                        })}
                    />
                    {errors.num_days && (
                        <span className="error-message">{errors.num_days.message}</span>
                    )}
                </div>

                {/* Budget */}
                <div className="form-group">
                    <label htmlFor="budget">
                        <DollarSign size={16} />
                        Budget (USD)
                    </label>
                    <div className="budget-input-wrapper">
                        <input
                            id="budget"
                            type="range"
                            min="100"
                            max="10000"
                            step="100"
                            {...register('budget', {
                                required: 'Budget is required',
                                min: { value: 100, message: 'Minimum budget is $100' },
                                valueAsNumber: true,
                            })}
                        />
                        <div className="budget-display">${budgetValue?.toLocaleString() || 1000}</div>
                    </div>
                    {errors.budget && (
                        <span className="error-message">{errors.budget.message}</span>
                    )}
                </div>

                {/* Interests */}
                <div className="form-group">
                    <label>
                        <Heart size={16} />
                        Interests (Select at least one)
                    </label>
                    <div className="interests-grid">
                        {INTERESTS.map((interest) => (
                            <button
                                key={interest.value}
                                type="button"
                                className={`interest-btn ${selectedInterests.includes(interest.value) ? 'selected' : ''}`}
                                onClick={() => toggleInterest(interest.value)}
                            >
                                <span className="interest-icon">{interest.icon}</span>
                                <span className="interest-label">{interest.label}</span>
                            </button>
                        ))}
                    </div>
                    {selectedInterests.length === 0 && (
                        <span className="info-message">Select your travel interests to personalize your itinerary</span>
                    )}
                </div>

                {/* Submit Button */}
                <button
                    type="submit"
                    className="btn btn-primary submit-btn"
                    disabled={isGenerating}
                >
                    {isGenerating ? (
                        <>
                            <Loader2 size={20} className="spinner" />
                            Generating Your Itinerary...
                        </>
                    ) : (
                        <>
                            Generate Itinerary
                        </>
                    )}
                </button>
            </form>
        </div>
    );
};

export default TripForm;
