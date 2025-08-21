import React from 'react';
import './WhyChooseUs.css';

const WhyChooseUs = () => {
  const reasons = [
    {
      icon: '🏆',
      title: 'Award-Winning Service',
      description: 'Recognized as the best real estate agency for 3 consecutive years'
    },
    {
      icon: '💎',
      title: 'Premium Listings',
      description: 'Exclusive access to properties before they hit the market'
    },
    {
      icon: '📊',
      title: 'Data-Driven Matching',
      description: 'Our algorithm finds properties tailored to your unique preferences'
    },
    {
      icon: '🤝',
      title: 'Trusted Network',
      description: 'Vetted professionals for all your home buying needs'
    }
  ];

  return (
    <section className="why-choose-us">
      <h2 className="section-title">Why Choose NovaDwell</h2>
      <div className="reasons-grid">
        {reasons.map((reason, index) => (
          <div className="glass-card fade-up" style={{ animationDelay: `${index * 100}ms` }} key={index}>
            <div className="reason-icon">{reason.icon}</div>
            <h3 className="reason-title">{reason.title}</h3>
            <p className="reason-description">{reason.description}</p>
          </div>
        ))}
      </div>
    </section>
  );
};

export default WhyChooseUs;