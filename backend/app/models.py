from .extensions import db
from werkzeug.security import generate_password_hash
from datetime import datetime
import sqlite3
import re

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @staticmethod
    def seed_admins():
        admins = [
            {
                'email': 'admin@novadwell.com',
                'password': generate_password_hash('admin123'),
                'role': 'admin'
            },
            {
                'email': 'agent@novadwell.com',
                'password': generate_password_hash('agent123'),
                'role': 'agent'
            }
        ]
        
        for admin_data in admins:
            if not User.query.filter_by(email=admin_data['email']).first():
                admin = User(**admin_data)
                db.session.add(admin)
        
        db.session.commit()
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }

def init_db():
    conn = sqlite3.connect("novadwell.db")
    c = conn.cursor()

    # Users table - ONLY these 4 columns
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT NOT NULL
                )''')

    # Properties table (only create if not exists)
    c.execute('''CREATE TABLE IF NOT EXISTS properties (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    price REAL,
                    status TEXT DEFAULT 'Available',
                    agent_id INTEGER,
                    FOREIGN KEY(agent_id) REFERENCES users(id)
                )''')

    # Reviews table
    c.execute('''CREATE TABLE IF NOT EXISTS reviews (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    property_id INTEGER,
                    rating INTEGER,
                    comment TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id),
                    FOREIGN KEY(property_id) REFERENCES properties(id)
                )''')

    # Inquiries table
    c.execute('''CREATE TABLE IF NOT EXISTS inquiries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    property_id INTEGER,
                    message TEXT,
                    status TEXT DEFAULT 'Pending',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id),
                    FOREIGN KEY(property_id) REFERENCES properties(id)
                )''')

    conn.commit()

    # ---------- Add missing columns to properties ----------
    existing_cols = [col[1] for col in c.execute("PRAGMA table_info(properties)").fetchall()]
    if "beds" not in existing_cols:
        c.execute("ALTER TABLE properties ADD COLUMN beds INTEGER DEFAULT 0")
    if "baths" not in existing_cols:
        c.execute("ALTER TABLE properties ADD COLUMN baths INTEGER DEFAULT 0")
    if "rating" not in existing_cols:
        c.execute("ALTER TABLE properties ADD COLUMN rating REAL DEFAULT 0")
    if "discount" not in existing_cols:
        c.execute("ALTER TABLE properties ADD COLUMN discount TEXT")
    if "image" not in existing_cols:
        c.execute("ALTER TABLE properties ADD COLUMN image TEXT")
    conn.commit()

    # ---------- Populate default properties ----------
    c.execute("SELECT COUNT(*) FROM properties")
    if c.fetchone()[0] == 0:
        properties = [
            ("Beachfront Villa", "Miami, FL", 2500000, "Available", None, 5, 4, 4.8, "10% OFF", "beachfront_villa.jpg"),
            ("Modern Apartment", "New York, NY", 1200000, "Available", None, 3, 2, 4.5, None, "modern_apartment.jpg"),
            ("Country House", "Nashville, TN", 850000, "Available", None, 4, 3, 4.7, "5% OFF", "country_house.jpg"),
            ("Mountain Cabin", "Aspen, CO", 1050000, "Available", None, 3, 2, 4.9, None, "mountain_cabin.jpg"),
            ("Suburban Home", "Dallas, TX", 650000, "Available", None, 4, 3, 4.6, "8% OFF", "suburban_home.jpg"),
            ("Penthouse", "Los Angeles, CA", 3800000, "Available", None, 5, 5, 4.9, None, "penthouse.jpg"),
            ("Farmhouse", "Austin, TX", 900000, "Available", None, 4, 3, 4.7, "6% OFF", "farmhouse.jpg"),
            ("Townhouse", "Chicago, IL", 750000, "Available", None, 3, 2, 4.5, None, "townhouse.jpg"),
            ("Studio Apartment", "San Francisco, CA", 550000, "Available", None, 1, 1, 4.3, "4% OFF", "studio_apartment.jpg"),
            ("Duplex", "Houston, TX", 800000, "Available", None, 4, 3, 4.6, None, "duplex.jpg"),
            ("Mansion", "Beverly Hills, CA", 9200000, "Available", None, 7, 6, 5.0, "12% OFF", "mansion.jpg"),
            ("Loft", "Seattle, WA", 680000, "Available", None, 2, 2, 4.4, None, "loft.jpg"),
            ("Bungalow", "Orlando, FL", 450000, "Available", None, 2, 1, 4.2, "3% OFF", "bungalow.jpg"),
            ("Eco Home", "Portland, OR", 1100000, "Available", None, 3, 2, 4.8, None, "eco_home.jpg"),
            ("Lake House", "Lake Tahoe, NV", 1400000, "Available", None, 4, 3, 4.9, "7% OFF", "lake_house.jpg"),
            ("Desert Villa", "Phoenix, AZ", 1050000, "Available", None, 3, 3, 4.7, None, "desert_villa.jpg"),
            ("Colonial House", "Boston, MA", 1300000, "Available", None, 5, 4, 4.6, "5% OFF", "colonial_house.jpg"),
            ("Resort Villa", "Honolulu, HI", 4200000, "Available", None, 6, 5, 5.0, None, "resort_villa.jpg"),
            ("Tiny Home", "Denver, CO", 250000, "Available", None, 1, 1, 4.1, "2% OFF", "tiny_home.jpg"),
            ("Modern Villa", "San Diego, CA", 2100000, "Available", None, 4, 4, 4.8, None, "modern_villa.jpg")
        ]
        c.executemany("""INSERT INTO properties 
                         (title, description, price, status, agent_id, beds, baths, rating, discount, image) 
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", properties)
        conn.commit()

    conn.close()