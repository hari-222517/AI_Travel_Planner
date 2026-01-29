import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import TripForm from './components/TripForm';
import ItineraryDisplay from './components/ItineraryDisplay';
import TripsList from './components/TripsList';
import './App.css';

function App() {
    return (
        <Router>
            <div className="app">
                <nav className="navbar">
                    <div className="container">
                        <div className="navbar-content">
                            <Link to="/" className="logo">
                            <span className="logo-icon">✈️</span>
                            <span className="logo-text">AI Travel Planner</span>
                            </Link>

                            <div className="nav-links">
                                <Link to="/" className="nav-link">New Trip</Link>
                                <Link to="/trips" className="nav-link">Saved Trips</Link>
                            </div>
                        </div>
                    </div>
                </nav>

                <main className="main-content">
                    <Routes>
                        <Route path="/" element={<TripForm />} />
                        <Route path="/trips" element={<TripsList />} />
                        <Route path="/itinerary/:id" element={<ItineraryDisplay />} />
                    </Routes>
                </main>

                <footer className="footer">
                    <div className="container">
                        <p>Powered by LangGraph & Groq AI</p>
                    </div>
                </footer>
            </div>
        </Router>
    );
}

export default App;
