import React from 'react';
import './Footer.css';
import { FaFacebook, FaTwitter, FaInstagram, FaMapMarkerAlt, FaPhone, FaEnvelope } from 'react-icons/fa';

const Footer = () => {
  return (
    <footer className="footer">
      <div className="footer-container">
        {/* Column 1: Logo & Socials */}
        <div className="footer-column">
          <h3 className="footer-logo">NovaDwell</h3>
          <div className="social-icons">
            <a href="#"><FaFacebook /></a>
            <a href="#"><FaTwitter /></a>
            <a href="#"><FaInstagram /></a>
          </div>
        </div>

        {/* Column 2: Quick Links */}
        <div className="footer-column">
          <h4>Quick Links</h4>
          <ul>
            <li><a href="/">Home</a></li>
            <li><a href="/properties">Properties</a></li>
            <li><a href="/about">About Us</a></li>
            <li><a href="/contact">Contact</a></li>
          </ul>
        </div>

        {/* Column 3: Contact Info */}
        <div className="footer-column">
          <h4>Contact Us</h4>
          <ul>
            <li><FaMapMarkerAlt /> 123 Estate Ave, City</li>
            <li><FaPhone /> +(91) 879-879-7467</li>
            <li><FaEnvelope /> info@novadwell.com</li>
          </ul>
        </div>
      </div>

      {/* Copyright */}
      <div className="copyright">
        &copy; {new Date().getFullYear()} NovaDwell. All rights reserved.
      </div>
    </footer>
  );
};

export default Footer;