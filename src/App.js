// App.js (updated)
import React from "react";
import Navbar from "./components/Navbar";
import Hero from "./components/Hero";
import AboutUs from "./components/AboutUs";
import WhyChooseUs from "./components/WhyChooseUs";
import FeaturedProperties from "./components/FeaturedProperties";
import Footer from './components/Footer';
import './App.css'; // We'll create this CSS file

function App() {
  return (
    <div className="app-container">
      <Navbar />
      <Hero />
      
      {/* Styled Login/Register Buttons */}
      <div className="auth-buttons-container">
        <button 
          className="auth-btn login-btn" 
          onClick={() => window.location.href = 'http://localhost:5000/login'}
        >
          <i className="fas fa-sign-in-alt"></i>
          Login
        </button>
        <button 
          className="auth-btn register-btn"
          onClick={() => window.location.href = 'http://localhost:5000/register'}
        >
          <i className="fas fa-user-plus"></i>
          Register
        </button>
      </div>

      <FeaturedProperties />
      <main className="main-content">
        <div className="glass-card fade-up">
          <AboutUs />
        </div>

        <div className="glass-card fade-up">
          <WhyChooseUs />
        </div>
      </main>
      
      <Footer />
    </div>
  );
}

export default App;



