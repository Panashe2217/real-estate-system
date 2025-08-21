import React, { useState, useRef } from 'react';
import './Navbar.css';

const Navbar = () => {
  const [isOpen, setIsOpen] = useState(false);
  const navRef = useRef(null);

  const toggleMenu = () => {
    setIsOpen(!isOpen);
  };

  // Function to handle navigation
  const navigateTo = (path) => {
    window.location.href = path;
    setIsOpen(false); // Close mobile menu after navigation
  };

  return (
    <nav className="navbar" ref={navRef}>
      <div className="nav-container">
        {/* Logo with correct backend path */}
        <a href="/" className="nav-logo" onClick={(e) => {
          e.preventDefault();
          navigateTo('/');
        }}>
          <img 
            src="http://localhost:5000/static/images/logo.png" 
            alt="NovaDwell Logo" 
            className="logo-image"
            onError={(e) => {
              // Fallback if image doesn't load
              e.target.style.display = 'none';
              console.error('Logo failed to load, check the path: http://localhost:5000/static/images/logo.png');
            }}
          />
          NovaDwell Real Estate
        </a>

        {/* Mobile Menu Button */}
        <button
          className={`mobile-menu-button ${isOpen ? 'open' : ''}`}
          onClick={toggleMenu}
          aria-label="Menu"
          aria-expanded={isOpen}
        >
          <span className="menu-icon">☰</span>
        </button>

      
      </div>
    </nav>
  );
};

export default Navbar;