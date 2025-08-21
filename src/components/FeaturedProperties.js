import React, { useState } from "react";
import './FeaturedProperties.css';

// Import your property images
import beachfrontVilla from "../assets/properties/beachfront_villa.jpg";
import modernApartment from "../assets/properties/modern_apartment.jpg";
import countryHouse from "../assets/properties/country_house.jpg";
import mountainCabin from "../assets/properties/mountain_cabin.jpg";
import suburbanHome from "../assets/properties/suburban_home.jpg";
import penthouse from "../assets/properties/penthouse.jpg";
import farmhouse from "../assets/properties/farmhouse.jpg";
import townhouse from "../assets/properties/townhouse.jpg";
import studioApartment from "../assets/properties/studio_apartment.jpg";
import duplex from "../assets/properties/duplex.jpg";
import mansion from "../assets/properties/mansion.jpg";
import loft from "../assets/properties/loft.jpg";
import bungalow from "../assets/properties/bungalow.jpg";
import ecoHome from "../assets/properties/eco_home.jpg";
import lakeHouse from "../assets/properties/lake_house.jpg";
import desertVilla from "../assets/properties/desert_villa.jpg";
import colonialHouse from "../assets/properties/colonial_house.jpg";
import resortVilla from "../assets/properties/resort_villa.jpg";
import tinyHome from "../assets/properties/tiny_home.jpg";
import modernVilla from "../assets/properties/modern_villa.jpg";

const properties = [
  { id: 1, title: "Beachfront Villa", location: "Miami, FL", price: "$2,500,000", beds: 5, baths: 4, rating: 4.8, discount: "10% OFF", image: beachfrontVilla },
  { id: 2, title: "Modern Apartment", location: "New York, NY", price: "$1,200,000", beds: 3, baths: 2, rating: 4.5, discount: null, image: modernApartment },
  { id: 3, title: "Country House", location: "Nashville, TN", price: "$850,000", beds: 4, baths: 3, rating: 4.7, discount: "5% OFF", image: countryHouse },
  { id: 4, title: "Mountain Cabin", location: "Aspen, CO", price: "$1,050,000", beds: 3, baths: 2, rating: 4.9, discount: null, image: mountainCabin },
  { id: 5, title: "Suburban Home", location: "Dallas, TX", price: "$650,000", beds: 4, baths: 3, rating: 4.6, discount: "8% OFF", image: suburbanHome },
  { id: 6, title: "Penthouse", location: "Los Angeles, CA", price: "$3,800,000", beds: 5, baths: 5, rating: 4.9, discount: null, image: penthouse },
  { id: 7, title: "Farmhouse", location: "Austin, TX", price: "$900,000", beds: 4, baths: 3, rating: 4.7, discount: "6% OFF", image: farmhouse },
  { id: 8, title: "Townhouse", location: "Chicago, IL", price: "$750,000", beds: 3, baths: 2, rating: 4.5, discount: null, image: townhouse },
  { id: 9, title: "Studio Apartment", location: "San Francisco, CA", price: "$550,000", beds: 1, baths: 1, rating: 4.3, discount: "4% OFF", image: studioApartment },
  { id: 10, title: "Duplex", location: "Houston, TX", price: "$800,000", beds: 4, baths: 3, rating: 4.6, discount: null, image: duplex },
  { id: 11, title: "Mansion", location: "Beverly Hills, CA", price: "$9,200,000", beds: 7, baths: 6, rating: 5.0, discount: "12% OFF", image: mansion },
  { id: 12, title: "Loft", location: "Seattle, WA", price: "$680,000", beds: 2, baths: 2, rating: 4.4, discount: null, image: loft },
  { id: 13, title: "Bungalow", location: "Orlando, FL", price: "$450,000", beds: 2, baths: 1, rating: 4.2, discount: "3% OFF", image: bungalow },
  { id: 14, title: "Eco Home", location: "Portland, OR", price: "$1,100,000", beds: 3, baths: 2, rating: 4.8, discount: null, image: ecoHome },
  { id: 15, title: "Lake House", location: "Lake Tahoe, NV", price: "$1,400,000", beds: 4, baths: 3, rating: 4.9, discount: "7% OFF", image: lakeHouse },
  { id: 16, title: "Desert Villa", location: "Phoenix, AZ", price: "$1,050,000", beds: 3, baths: 3, rating: 4.7, discount: null, image: desertVilla },
  { id: 17, title: "Colonial House", location: "Boston, MA", price: "$1,300,000", beds: 5, baths: 4, rating: 4.6, discount: "5% OFF", image: colonialHouse },
  { id: 18, title: "Resort Villa", location: "Honolulu, HI", price: "$4,200,000", beds: 6, baths: 5, rating: 5.0, discount: null, image: resortVilla },
  { id: 19, title: "Tiny Home", location: "Denver, CO", price: "$250,000", beds: 1, baths: 1, rating: 4.1, discount: "2% OFF", image: tinyHome },
  { id: 20, title: "Modern Villa", location: "San Diego, CA", price: "$2,100,000", beds: 4, baths: 4, rating: 4.8, discount: null, image: modernVilla },
];


function parsePriceString(str) {
  if (!str) return 0;
  const cleaned = String(str).replace(/[^0-9.]/g, "");
  return Number(cleaned) || 0;
}

function FeaturedProperties() {
  const [search, setSearch] = useState("");
  const [minPrice, setMinPrice] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [minRating, setMinRating] = useState("");

  const filteredProperties = properties.filter((property) => {
    const matchesSearch =
      property.title.toLowerCase().includes(search.toLowerCase()) ||
      property.location.toLowerCase().includes(search.toLowerCase());

    const priceValue = parsePriceString(property.price);
    const minPriceValue = minPrice ? parsePriceString(minPrice) : 0;
    const maxPriceValue = maxPrice ? parsePriceString(maxPrice) : Infinity;

    const matchesPrice = priceValue >= minPriceValue && priceValue <= maxPriceValue;
    const matchesRating = minRating ? property.rating >= Number(minRating) : true;

    return matchesSearch && matchesPrice && matchesRating;
  });

  return (
    <section className="featured-properties">
      <div className="container">
        <h2 className="section-title">Featured Properties</h2>
        
        {/* Search & Filter Bar */}
        <div className="search-filter-container">
          <input
            type="text"
            placeholder="Search by title or location"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="search-input"
          />

          <div className="filter-group">
            <input
              type="text"
              placeholder="Min Price"
              value={minPrice}
              onChange={(e) => setMinPrice(e.target.value)}
              className="price-input"
            />
            <input
              type="text"
              placeholder="Max Price"
              value={maxPrice}
              onChange={(e) => setMaxPrice(e.target.value)}
              className="price-input"
            />
            <select
              value={minRating}
              onChange={(e) => setMinRating(e.target.value)}
              className="rating-select"
            >
              <option value="">Min Rating</option>
              <option value="4">4+ Stars</option>
              <option value="4.5">4.5+ Stars</option>
              <option value="5">5 Stars</option>
            </select>
          </div>
        </div>

        {/* Properties Container */}
        <div className="properties-container">
          {filteredProperties.length > 0 ? (
            filteredProperties.map((property) => (
              <div key={property.id} className="property-card">
                <div className="property-image-container">
                  <img
                    src={property.image}
                    alt={property.title}
                    className="property-image"
                  />
                  {property.discount && (
                    <span className="discount-badge">{property.discount}</span>
                  )}
                </div>
                <div className="property-details">
                  <h3 className="property-title">{property.title}</h3>
                  <p className="property-location">{property.location}</p>
                  <p className="property-price">{property.price}</p>
                  <div className="property-features">
                    <span>{property.beds} Beds</span>
                    <span>{property.baths} Baths</span>
                  </div>
                  <div className="property-rating">
                    <span className="rating-value">{property.rating}</span>
                    <span className="rating-stars">★★★★★</span>
                  </div>
                </div>
              </div>
            ))
          ) : (
            <p className="no-results">No properties found matching your criteria</p>
          )}
        </div>
      </div>
    </section>
  );
}

export default FeaturedProperties;