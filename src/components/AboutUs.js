import React from 'react';
import './AboutUs.css';

const AboutUs = () => {
  return (
    <section className="about-section">
      <div className="glass-card fade-up">
        <h2 className="section-title">About NovaDwell</h2>
        <div className="about-content">
          <p className="about-text">
            Founded in 2010, NovaDwell has revolutionized real estate with our innovative approach 
            to property matching. Our team of expert agents combines cutting-edge technology with 
            personalized service to find your perfect home.
          </p>
          <div className="stats-grid">
            <div className="stat-item">
              <span className="stat-number">10,000+</span>
              <span className="stat-label">Happy Clients</span>
            </div>
            <div className="stat-item">
              <span className="stat-number">$5B+</span>
              <span className="stat-label">Properties Sold</span>
            </div>
            <div className="stat-item">
              <span className="stat-number">15</span>
              <span className="stat-label">Awards Won</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default AboutUs;