from main import create_app
from extensions import db
from models import User

app = create_app()

with app.app_context():
    db.create_all()
    if not User.query.filter_by(email='admin@novadwell.com').first():
        User.seed_admins()
        print("Database initialized with admin accounts!")
    else:
        print("Admin accounts already exist")