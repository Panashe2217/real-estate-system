from flask import Flask
from .extensions import db, bcrypt
from config import Config
from flask_cors import CORS

def create_app(config_class=Config):
    app = Flask(
        __name__,
        static_folder="../static",
        static_url_path="/static",
        template_folder="templates"
    )
    
    app.config.from_object(config_class)
    
    # Enable CORS for frontend requests
    CORS(app)

    # Initialize extensions
    db.init_app(app)
    bcrypt.init_app(app)
    
    # Register blueprints/routes
    from . import routes
    app.register_blueprint(routes.bp)
    
    # Initialize database
    with app.app_context():
        db.create_all()
        from .models import User
        # Check if we need to seed admins
        if not User.query.filter_by(role='admin').first():
            User.seed_admins()
            print("✅ Database initialized with admin accounts!")
    
    return app
