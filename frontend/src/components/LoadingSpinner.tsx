import React from 'react';
import './LoadingSpinner.css';

const LoadingSpinner: React.FC = () => {
    return (
        <div className="loading-container">
            <div className="loading-spinner">
                <div className="plane-wrapper">
                    <svg className="plane" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <path d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z" />
                    </svg>
                </div>
                <div className="loading-text">
                    <h3>Planning Your Perfect Trip</h3>
                    <p>Our AI is crafting a personalized itinerary just for you...</p>
                </div>
            </div>
        </div>
    );
};

export default LoadingSpinner;
