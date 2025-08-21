from main import app
from models import User

with app.app_context():
    admins = User.query.filter_by(role='admin').all()
    print(f"Found {len(admins)} admin accounts:")
    for admin in admins:
        print(f"- {admin.email}")