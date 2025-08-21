from flask import (Blueprint, render_template, request, redirect, 
                   url_for, session, flash, jsonify, abort, send_from_directory)
from .extensions import db, bcrypt
from .models import User, init_db
from functools import wraps
import sqlite3
import os
import re
from werkzeug.security import generate_password_hash
from datetime import datetime

# SINGLE Blueprint declaration - keep only this one
bp = Blueprint('main', __name__)

def add_is_active_column():
    """Add is_active column to users table if it doesn't exist"""
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        # Check if is_active column exists
        c.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in c.fetchall()]
        
        if 'is_active' not in columns:
            c.execute("ALTER TABLE users ADD COLUMN is_active BOOLEAN DEFAULT 1")
            conn.commit()
            print("✅ Added is_active column to users table")
        
        conn.close()
    except Exception as e:
        print(f"Error adding is_active column: {e}")

# Call this function in your initialization
add_is_active_column()
# ▲ Add the function call here


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session or session.get("user_role") != "admin":
            abort(403)
        return f(*args, **kwargs)
    return decorated

def agent_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session or session.get("user_role") != "agent":
            abort(403)
        return f(*args, **kwargs)
    return decorated

# Routes
@bp.route("/")
def home():
    return redirect(url_for("main.login"))

@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        conn = None
        try:
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "").strip()
            role = request.form.get("role", "user")

            # Validate inputs
            if not all([email, password]):
                flash("Please fill all required fields", "danger")
                return render_template("register.html", 
                                     email=email, 
                                     role=role)

            if len(password) < 8:
                flash("Password must be at least 8 characters", "danger")
                return render_template("register.html",
                                     email=email,
                                     role=role)

            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                flash("Invalid email format", "danger")
                return render_template("register.html",
                                     email=email,
                                     role=role)

            # Hash password
            hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')

            # Database operation
            conn = sqlite3.connect("novadwell.db")
            c = conn.cursor()

            # Check if email exists
            c.execute("SELECT email FROM users WHERE email = ?", (email,))
            if c.fetchone():
                flash("Email already registered", "danger")
                return render_template("register.html",
                                     email=email,
                                     role=role)

            # Insert new user (without username)
            c.execute("""
                INSERT INTO users (email, password, role)
                VALUES (?, ?, ?)
            """, (email, hashed_pw, role))

            conn.commit()
            flash(f"Registration successful as {role}! Please login", "success")
            return redirect(url_for("main.login"))

        except sqlite3.IntegrityError as e:
            if conn:
                conn.rollback()
            flash("Registration failed. Please try again.", "danger")
            print(f"Database error: {e}")
            return render_template("register.html",
                                 email=email,
                                 role=role)
        except Exception as e:
            if conn:
                conn.rollback()
            flash("An unexpected error occurred", "danger")
            print(f"Error: {e}")
            return render_template("register.html",
                                 email=email,
                                 role=role)
        finally:
            if conn:
                conn.close()

    return render_template("register.html")

# Add the missing register_agent route
@bp.route('/admin/register_agent', methods=['POST'])
@admin_required
def register_agent():
    """Register a new agent (admin only)"""
    conn = None
    try:
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()

        if not all([email, password]):
            flash("Please fill all required fields", "danger")
            return redirect(url_for("main.admin_dashboard"))

        if len(password) < 8:
            flash("Password must be at least 8 characters", "danger")
            return redirect(url_for("main.admin_dashboard"))

        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash("Invalid email format", "danger")
            return redirect(url_for("main.admin_dashboard"))

        # Hash password
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')

        # Database operation
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()

        # Check if email exists
        c.execute("SELECT email FROM users WHERE email = ?", (email,))
        if c.fetchone():
            flash("Email already registered", "danger")
            return redirect(url_for("main.admin_dashboard"))

        # Insert new agent
        c.execute("""
            INSERT INTO users (email, password, role)
            VALUES (?, ?, ?)
        """, (email, hashed_pw, "agent"))

        conn.commit()
        flash("Agent registered successfully!", "success")
        return redirect(url_for("main.admin_dashboard"))

    except sqlite3.IntegrityError as e:
        if conn:
            conn.rollback()
        flash("Agent registration failed. Please try again.", "danger")
        print(f"Database error: {e}")
        return redirect(url_for("main.admin_dashboard"))
    except Exception as e:
        if conn:
            conn.rollback()
        flash("An unexpected error occurred", "danger")
        print(f"Error: {e}")
        return redirect(url_for("main.admin_dashboard"))
    finally:
        if conn:
            conn.close()

@bp.route('/admin/add_property', methods=['POST'])
@admin_required
def add_property():
    """Add a new property (admin only)"""
    conn = None
    try:
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", 0)
        beds = request.form.get("beds", 0)
        baths = request.form.get("baths", 0)
        
        if not all([title, description, price]):
            flash("Please fill all required fields", "danger")
            return redirect(url_for("main.admin_dashboard"))
        
        # Handle image upload
        image = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                # Simple filename handling - in production, use secure_filename
                image = file.filename
                # Save file to properties directory
                properties_dir = os.path.join(os.path.dirname(__file__), '../static/properties')
                os.makedirs(properties_dir, exist_ok=True)
                file.save(os.path.join(properties_dir, image))
        
        # Database operation
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        # Insert new property
        c.execute("""
            INSERT INTO properties (title, description, price, beds, baths, image, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (title, description, float(price), int(beds), int(baths), image, "Available"))
        
        conn.commit()
        flash("Property added successfully!", "success")
        return redirect(url_for("main.admin_dashboard"))
        
    except Exception as e:
        if conn:
            conn.rollback()
        flash("Error adding property", "danger")
        print(f"Error: {e}")
        return redirect(url_for("main.admin_dashboard"))
    finally:
        if conn:
            conn.close()            

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()

        # Basic validation
        if not email or not password:
            flash("Please enter both email and password", "warning")
            return render_template("login.html", email=email)

        try:
            conn = sqlite3.connect("novadwell.db")
            c = conn.cursor()
            
            c.execute("""
                SELECT id, email, password, role 
                FROM users 
                WHERE email = ?
            """, (email,))
            user = c.fetchone()

            if user and bcrypt.check_password_hash(user[2], password):
                # Secure session setup
                session.clear()
                session["user_id"] = user[0]
                session["user_email"] = user[1]
                session["user_role"] = user[3]
                
                flash("Login successful!", "success")
                
                # Role-based redirect
                if user[3] == "admin":
                    return redirect(url_for("main.admin_dashboard"))
                elif user[3] == "agent":
                    return redirect(url_for("main.agent_dashboard"))
                return redirect(url_for("main.user_dashboard"))
            
            flash("Invalid email or password", "danger")
            return render_template("login.html", email=email)

        except sqlite3.Error as e:
            flash("Database error during login", "danger")
            print(f"Database error: {e}")
            return render_template("login.html", email=email)
            
        finally:
            if conn:
                conn.close()
    
    return render_template("login.html")

# ---------- DASHBOARD ROUTES ----------

@bp.route("/dashboard/admin")
def admin_dashboard():
    if "user_id" not in session or session.get("user_role") != "admin":
        return redirect(url_for("main.login"))
    
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        # Get properties
        c.execute("SELECT * FROM properties")
        properties = c.fetchall()
        
        # Get inquiries with proper joins
        c.execute("""
            SELECT inquiries.*, properties.title as property_title, users.email as user_email
            FROM inquiries 
            LEFT JOIN properties ON inquiries.property_id = properties.id
            LEFT JOIN users ON inquiries.user_id = users.id
            ORDER BY inquiries.created_at DESC
        """)
        inquiries = c.fetchall()
        
        # Process inquiries to convert date strings to datetime objects
        processed_inquiries = []
        for inquiry in inquiries:
            inquiry_list = list(inquiry)
            # Check if date is at index 5 (adjust if needed based on your schema)
            date_index = 5  # Adjust this based on your actual inquiry table structure
            if len(inquiry_list) > date_index:
                try:
                    date_str = inquiry_list[date_index]
                    if date_str:
                        # Try different date formats
                        try:
                            date_obj = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
                        except ValueError:
                            try:
                                date_obj = datetime.strptime(date_str, '%Y-%m-%d %H:%M')
                            except ValueError:
                                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                        inquiry_list[date_index] = date_obj
                except (ValueError, TypeError):
                    pass  # Keep original value if conversion fails
            
            processed_inquiries.append(tuple(inquiry_list))
        
        # Get reviews with proper joins
        c.execute("""
            SELECT reviews.*, properties.title as property_title, users.email as user_email
            FROM reviews 
            LEFT JOIN properties ON reviews.property_id = properties.id
            LEFT JOIN users ON reviews.user_id = users.id
            ORDER BY reviews.created_at DESC
        """)
        reviews = c.fetchall()
        
        # Get user count
        c.execute("SELECT COUNT(*) FROM users")
        user_count = c.fetchone()[0]
        
        # Get property count
        c.execute("SELECT COUNT(*) FROM properties")
        property_count = c.fetchone()[0]
        
        # Get pending inquiries count
        c.execute("SELECT COUNT(*) FROM inquiries WHERE status = 'Pending'")
        pending_inquiries_count = c.fetchone()[0]
        
        # Get reviews count
        c.execute("SELECT COUNT(*) FROM reviews")
        reviews_count = c.fetchone()[0]
        
        # Get all users
        c.execute("SELECT id, email, role FROM users")
        users = c.fetchall()
        
        # Get all agents - handle missing is_active column
        try:
            # Try to get agents with is_active column
            c.execute("SELECT id, email, is_active FROM users WHERE role = 'agent'")
            agents = c.fetchall()
        except sqlite3.OperationalError:
            # If is_active column doesn't exist, get agents without it
            c.execute("SELECT id, email FROM users WHERE role = 'agent'")
            agents = [(agent[0], agent[1], True) for agent in c.fetchall()]  # Default to active
        
        # Debug: Print data to see what's being fetched
        print(f"Fetched {len(reviews)} reviews")
        print(f"Fetched {len(processed_inquiries)} inquiries")
        
        return render_template("admin_dashboard.html",
                             properties=properties,
                             inquiries=processed_inquiries,
                             reviews=reviews,
                             user_count=user_count,
                             property_count=property_count,
                             pending_inquiries_count=pending_inquiries_count,
                             reviews_count=reviews_count,
                             users=users,
                             agents=agents)
    except Exception as e:
        print(f"Error in admin dashboard: {e}")
        return "An error occurred while loading the dashboard", 500
    finally:
        if conn:
            conn.close()

@bp.route("/dashboard/agent")
def agent_dashboard():
    if "user_id" not in session or session.get("user_role") != "agent":
        return redirect(url_for("main.login"))
    
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        # Get agent's properties
        c.execute("SELECT * FROM properties WHERE agent_id=?", (session["user_id"],))
        properties = c.fetchall()
        
        # Get inquiries for agent's properties
        c.execute("""SELECT inquiries.*, properties.title as property_title, users.email as user_email
                     FROM inquiries 
                     JOIN properties ON inquiries.property_id = properties.id
                     LEFT JOIN users ON inquiries.user_id = users.id
                     WHERE properties.agent_id=?""", (session["user_id"],))
        inquiries = c.fetchall()
        
        # Calculate estimated commission (5% of total property value)
        total_value = sum(prop[3] for prop in properties)  # Assuming price is at index 3
        total_commission = total_value * 0.05
        
        return render_template("agent_dashboard.html",
                             properties=properties,
                             inquiries=inquiries,
                             total_commission=total_commission)
    except Exception as e:
        print(f"Error in agent dashboard: {e}")
        return "An error occurred while loading the dashboard", 500
    finally:
        if conn:
            conn.close()

            

@bp.route("/dashboard/user")
def user_dashboard():
    # Check if user is logged in
    if "user_id" not in session:
        flash("Please login to access this page", "danger")
        return redirect(url_for("main.login"))

    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        # Get available properties with all needed fields including image
        c.execute("SELECT id, title, description, price, status, image FROM properties WHERE status='Available'")
        properties = c.fetchall()
        
        # Get reviews with property titles
        c.execute("""SELECT reviews.*, properties.title 
                     FROM reviews 
                     JOIN properties ON reviews.property_id = properties.id""")
        reviews = c.fetchall()
        
        # Get user's inquiries with property information
        c.execute("""
            SELECT inquiries.*, properties.title as property_title 
            FROM inquiries 
            LEFT JOIN properties ON inquiries.property_id = properties.id 
            WHERE inquiries.user_id = ?
            ORDER BY inquiries.created_at DESC
        """, (session["user_id"],))
        inquiries = c.fetchall()
        
        # Get user's name for greeting
        c.execute("SELECT email FROM users WHERE id = ?", (session["user_id"],))
        user_email = c.fetchone()[0]
        
        # Debug: Print inquiries to see what's being fetched
        print(f"User {session['user_id']} has {len(inquiries)} inquiries:")
        for inquiry in inquiries:
            print(f"  Inquiry: {inquiry}")
        
        return render_template("user_dashboard.html",
                            properties=properties,
                            reviews=reviews,
                            inquiries=inquiries,
                            name=user_email)

    except Exception as e:
        flash("Error loading dashboard", "danger")
        print(f"Dashboard error: {e}")
        return redirect(url_for("main.login"))
    finally:
        if conn:
            conn.close()
@bp.route("/user/inquire/<int:property_id>", methods=["POST"])
def inquire(property_id):
    if "user_role" in session and session["user_role"] == "user":
        message = request.form["message"]
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        c.execute("INSERT INTO inquiries (user_id, property_id, message) VALUES (?, ?, ?)",
                  (session["user_id"], property_id, message))
        conn.commit()
        conn.close()
        flash("Inquiry sent successfully.", "success")
        return redirect(url_for("main.user_dashboard"))

@bp.route("/user/review/<int:property_id>", methods=["POST"])
def review(property_id):
    if "user_role" in session and session["user_role"] == "user":
        rating = int(request.form["rating"])
        comment = request.form["comment"]
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        c.execute("INSERT INTO reviews (user_id, property_id, rating, comment) VALUES (?, ?, ?, ?)",
                  (session["user_id"], property_id, rating, comment))
        conn.commit()
        conn.close()
        flash("Review submitted successfully.", "success")
        return redirect(url_for("main.user_dashboard"))

@bp.route("/dashboard/agent/stats")
def agent_dashboard_stats(): 
    if "user_role" in session and session["user_role"] == "agent":
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        c.execute("SELECT * FROM properties WHERE agent_id=?", (session["user_id"],))
        properties = c.fetchall()
        c.execute("""SELECT inquiries.id, inquiries.message, inquiries.status, inquiries.property_id
                     FROM inquiries JOIN properties ON inquiries.property_id = properties.id
                     WHERE properties.agent_id=?""", (session["user_id"],))
        inquiries = c.fetchall()
        conn.close()
        return render_template("agent_dashboard.html", properties=properties, inquiries=inquiries)
    return redirect(url_for("main.login"))

@bp.route("/agent/update_property_status/<int:property_id>", methods=["POST"])
def update_status(property_id):
    if "user_role" in session and session["user_role"] == "agent":
        status = request.form["status"]
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        c.execute("UPDATE properties SET status=? WHERE id=?", (status, property_id))
        conn.commit()
        conn.close()
        flash("Property status updated.", "success")
        return redirect(url_for("main.agent_dashboard"))

@bp.route("/logout")
def logout():
    # Clear the session
    session.clear()
    # Redirect to the login page
    return redirect(url_for("main.login"))

@bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        
        if not email:
            flash("Please enter your email address", "warning")
            return render_template("forgot_password.html")
        
        # Check if email exists in database
        conn = None
        try:
            conn = sqlite3.connect("novadwell.db")
            c = conn.cursor()
            c.execute("SELECT id FROM users WHERE email = ?", (email,))
            user = c.fetchone()
            
            if user:
                flash("If this email exists, we've sent password reset instructions", "success")
            else:
                flash("If this email exists, we've sent password reset instructions", "success")
            
            return redirect(url_for("main.login"))
            
        except sqlite3.Error as e:
            flash("Error processing your request", "danger")
            print(f"Database error: {e}")
            return render_template("forgot_password.html", email=email)
            
        finally:
            if conn:
                conn.close()
    
    return render_template("forgot_password.html")

@bp.route('/property_images/<path:filename>')
def property_images(filename):
    # Convert camelCase to snake_case
    filename_snake = re.sub(r'(?<!^)(?=[A-Z])', '_', filename).lower()
    
    # Add .jpg extension if missing
    if not filename_snake.endswith('.jpg'):
        filename_snake += '.jpg'
    
    # Go up two levels from backend to main directory, then into src/assets/properties
    import os
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
    properties_dir = os.path.join(base_dir, 'src', 'assets', 'properties')
    
    try:
        return send_from_directory(properties_dir, filename_snake)
    except FileNotFoundError:
        print(f"Image not found: {filename_snake} in {properties_dir}")
        abort(404)

@bp.route('/admin/agents', methods=['GET', 'POST'])
@admin_required
def handle_agents():
    if request.method == 'GET':
        agents = User.query.filter_by(role='agent').all()
        return jsonify([agent.to_dict() for agent in agents])
    
    elif request.method == 'POST':
        data = request.get_json()
        
        # Validation
        if not data or 'password' not in data or data['password'] != data.get('confirm'):
            return jsonify({'error': 'Invalid data or passwords do not match'}), 400
            
        if User.query.filter((User.email == data['email']) | (User.username == data['username'])).first():
            return jsonify({'error': 'Username or email already exists'}), 409
            
        # Create agent
        new_agent = User(
            username=data['username'],
            email=data['email'],
            password=generate_password_hash(data['password']),
            role='agent'
        )
        db.session.add(new_agent)
        db.session.commit()
        
        return jsonify(new_agent.to_dict()), 201

@bp.route('/admin/agents/<int:agent_id>/status', methods=['PATCH'])
@admin_required
def update_agent_status(agent_id):
    agent = User.query.get_or_404(agent_id)
    if agent.role != 'agent':
        return jsonify({'error': 'User is not an agent'}), 400
        
    data = request.get_json()
    agent.is_active = data.get('is_active', False)
    db.session.commit()
    
    return jsonify(agent.to_dict())

# Initialize database on first request
@bp.before_app_request
def initialize_database():
    # Check if database needs initialization
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        if not c.fetchone():
            init_db()
            print("Database initialized!")
        conn.close()
    except Exception as e:
        print(f"Database initialization error: {e}")

@bp.route("/debug/user_inquiries")
def debug_user_inquiries():
    """Debug route to check user inquiries"""
    if "user_id" not in session:
        return "Please login first"
    
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        # Check inquiries table structure
        c.execute("PRAGMA table_info(inquiries)")
        columns = c.fetchall()
        result = "<h2>Inquiries Table Structure</h2><ul>"
        for col in columns:
            result += f"<li>{col[0]}: {col[1]} ({col[2]})</li>"
        result += "</ul>"
        
        # Check user's inquiries
        c.execute("SELECT * FROM inquiries WHERE user_id = ?", (session["user_id"],))
        user_inquiries = c.fetchall()
        result += f"<h2>User {session['user_id']} has {len(user_inquiries)} Inquiries</h2><ul>"
        for i, inquiry in enumerate(user_inquiries):
            result += f"<li><strong>Inquiry {i}:</strong> {inquiry}</li>"
        result += "</ul>"
        
        conn.close()
        return result
    except Exception as e:
        return f"Error: {e}"   

    # Edit User Route
@bp.route('/admin/edit_user/<int:user_id>', methods=['GET', 'POST'])
@admin_required
def edit_user(user_id):
    if request.method == 'POST':
        try:
            email = request.form.get('email')
            role = request.form.get('role')
            
            conn = sqlite3.connect("novadwell.db")
            c = conn.cursor()
            
            c.execute("UPDATE users SET email = ?, role = ? WHERE id = ?", 
                     (email, role, user_id))
            conn.commit()
            
            flash("User updated successfully!", "success")
            return redirect(url_for("main.admin_dashboard"))
            
        except Exception as e:
            if conn:
                conn.rollback()
            flash("Error updating user", "danger")
            print(f"Error: {e}")
            return redirect(url_for("main.admin_dashboard"))
        finally:
            if conn:
                conn.close()
    
    # GET request - fetch user data
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        c.execute("SELECT id, email, role FROM users WHERE id = ?", (user_id,))
        user = c.fetchone()
        
        if not user:
            flash("User not found", "danger")
            return redirect(url_for("main.admin_dashboard"))
        
        return render_template("edit_user.html", user=user)
        
    except Exception as e:
        flash("Error loading user data", "danger")
        print(f"Error: {e}")
        return redirect(url_for("main.admin_dashboard"))
    finally:
        if conn:
            conn.close()

# Edit Property Route
@bp.route('/admin/edit_property/<int:property_id>', methods=['GET', 'POST'])
@admin_required
def edit_property(property_id):
    conn = None
    try:
        if request.method == 'POST':
            # Handle form submission
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            price = request.form.get('price', '0')
            status = request.form.get('status', 'Available')
            beds = request.form.get('beds', '0')
            baths = request.form.get('baths', '0')
            
            # Validate required fields
            if not title or not price:
                flash("Title and price are required fields", "danger")
                return redirect(url_for('main.edit_property', property_id=property_id))
            
            conn = sqlite3.connect("novadwell.db")
            c = conn.cursor()
            
            # Update the property
            c.execute("""
                UPDATE properties 
                SET title = ?, description = ?, price = ?, status = ?, beds = ?, baths = ?
                WHERE id = ?
            """, (title, description, float(price), status, int(beds), int(baths), property_id))
            
            conn.commit()
            flash("Property updated successfully!", "success")
            return redirect(url_for("main.admin_dashboard"))
        
        # GET request - show edit form
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        c.execute("SELECT * FROM properties WHERE id = ?", (property_id,))
        property_data = c.fetchone()
        
        if not property_data:
            flash("Property not found", "danger")
            return redirect(url_for('main.admin_dashboard'))
        
        return render_template("edit_property.html", property=property_data)
        
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        flash("Database error while processing property", "danger")
        print(f"Database error: {e}")
        return redirect(url_for('main.admin_dashboard'))
    except ValueError as e:
        flash("Invalid input format (check numbers)", "danger")
        print(f"Value error: {e}")
        return redirect(url_for('main.edit_property', property_id=property_id))
    except Exception as e:
        flash("An unexpected error occurred", "danger")
        print(f"Unexpected error: {e}")
        return redirect(url_for('main.admin_dashboard'))
    finally:
        if conn:
            conn.close()


# Delete Routes
@bp.route('/admin/delete_user/<int:user_id>')
@admin_required
def delete_user(user_id):
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        # Don't allow self-deletion
        if user_id == session.get("user_id"):
            flash("You cannot delete your own account", "danger")
            return redirect(url_for("main.admin_dashboard"))
        
        c.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        
        flash("User deleted successfully!", "success")
        
    except Exception as e:
        if conn:
            conn.rollback()
        flash("Error deleting user", "danger")
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()
    
    return redirect(url_for("main.admin_dashboard"))

@bp.route('/admin/delete_property/<int:property_id>')
@admin_required
def delete_property(property_id):
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        c.execute("DELETE FROM properties WHERE id = ?", (property_id,))
        conn.commit()
        
        flash("Property deleted successfully!", "success")
        
    except Exception as e:
        if conn:
            conn.rollback()
        flash("Error deleting property", "danger")
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()
    
    return redirect(url_for("main.admin_dashboard"))

@bp.route('/admin/delete_review/<int:review_id>')
@admin_required
def delete_review(review_id):
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        c.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
        conn.commit()
        
        flash("Review deleted successfully!", "success")
        
    except Exception as e:
        if conn:
            conn.rollback()
        flash("Error deleting review", "danger")
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()
    
    return redirect(url_for("main.admin_dashboard"))  

# Edit Agent Route
@bp.route('/admin/edit_agent/<int:agent_id>', methods=['GET', 'POST'])
@admin_required
def edit_agent(agent_id):
    if request.method == 'POST':
        # Handle form submission
        email = request.form.get('email')
        try:
            conn = sqlite3.connect("novadwell.db")
            c = conn.cursor()
            c.execute("UPDATE users SET email = ? WHERE id = ?", (email, agent_id))
            conn.commit()
            flash("Agent updated successfully!", "success")
        except Exception as e:
            flash("Error updating agent", "danger")
            print(f"Error: {e}")
        finally:
            if conn:
                conn.close()
        return redirect(url_for('main.admin_dashboard'))
    
    # GET request - show edit form
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        c.execute("SELECT id, email FROM users WHERE id = ?", (agent_id,))
        agent = c.fetchone()
        return render_template("edit_agent.html", agent=agent)
    except Exception as e:
        flash("Error loading agent data", "danger")
        return redirect(url_for('main.admin_dashboard'))
    finally:
        if conn:
            conn.close()

# Toggle Agent Status Route
@bp.route('/admin/toggle_agent/<int:agent_id>/<int:status>')
@admin_required
def toggle_agent(agent_id, status):
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        # Check if is_active column exists, create if not
        c.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in c.fetchall()]
        
        if 'is_active' not in columns:
            c.execute("ALTER TABLE users ADD COLUMN is_active BOOLEAN DEFAULT 1")
            print("Added is_active column to users table")
        
        # Update agent status
        c.execute("UPDATE users SET is_active = ? WHERE id = ?", (bool(status), agent_id))
        conn.commit()
        
        status_text = "activated" if status else "deactivated"
        flash(f"Agent {status_text} successfully!", "success")
        
    except Exception as e:
        flash("Error updating agent status", "danger")
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()
    
    return redirect(url_for("main.admin_dashboard"))
@bp.route('/admin/mark_inquiry/<int:inquiry_id>/<status>')
@admin_required
def mark_inquiry(inquiry_id, status):
    """Mark inquiry as viewed or resolved"""
    try:
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        # Update inquiry status
        c.execute("UPDATE inquiries SET status = ? WHERE id = ?", (status, inquiry_id))
        conn.commit()
        
        flash(f"Inquiry marked as {status.lower()}!", "success")
        
    except Exception as e:
        flash("Error updating inquiry status", "danger")
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()
    
    return redirect(url_for("main.admin_dashboard"))
# Add this route to your routes.py file
@bp.route('/agent/add_property', methods=['POST'])
@agent_required
def agent_add_property():
    """Add a new property (agent only)"""
    conn = None
    try:
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", 0)
        beds = request.form.get("beds", 0)
        baths = request.form.get("baths", 0)
        status = request.form.get("status", "Available")
        
        if not all([title, description, price]):
            flash("Please fill all required fields", "danger")
            return redirect(url_for("main.agent_dashboard"))
        
        # Handle image upload
        image = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                # Simple filename handling - in production, use secure_filename
                image = file.filename
                # Save file to properties directory
                properties_dir = os.path.join(os.path.dirname(__file__), '../static/properties')
                os.makedirs(properties_dir, exist_ok=True)
                file.save(os.path.join(properties_dir, image))
        
        # Database operation
        conn = sqlite3.connect("novadwell.db")
        c = conn.cursor()
        
        # Insert new property with agent_id
        c.execute("""
            INSERT INTO properties (title, description, price, beds, baths, image, status, agent_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (title, description, float(price), int(beds), int(baths), image, status, session["user_id"]))
        
        conn.commit()
        flash("Property added successfully!", "success")
        return redirect(url_for("main.agent_dashboard"))
        
    except Exception as e:
        if conn:
            conn.rollback()
        flash("Error adding property", "danger")
        print(f"Error: {e}")
        return redirect(url_for("main.agent_dashboard"))
    finally:
        if conn:
            conn.close()