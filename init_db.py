from app import app, db
from models import User
from werkzeug.security import generate_password_hash
import os

def init_database():
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Check if admin exists
        admin = User.query.filter_by(username=os.getenv('ADMIN_USERNAME', 'admin')).first()
        
        if not admin:
            admin = User(username=os.getenv('ADMIN_USERNAME', 'admin'))
            admin.set_password(os.getenv('ADMIN_PASSWORD', 'admin123'))
            db.session.add(admin)
            db.session.commit()
            print("Admin user created successfully!")
        else:
            print("Admin user already exists!")
        
        print("Database initialized successfully!")

if __name__ == '__main__':
    init_database()
