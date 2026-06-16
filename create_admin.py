"""
Admin user creation and management script.
This script creates or updates an admin user with full database control privileges.

Usage:
    From project root: python create_admin.py

The script will:
1. Create a new admin user if it doesn't exist
2. Update the admin user password if it already exists
3. Ensure the admin user has all necessary privileges

Default Admin Credentials (on first run):
    Username: Admin
    Email: admin@example.com
    Password: admin404

IMPORTANT: Change these credentials after first login!
"""

from app import create_app
from models import db
from models.registry import User

app = create_app()

with app.app_context():
    # Admin user details
    username = 'Admin'
    email = 'admin@example.com'
    password = 'admin404'

    # Check if admin user already exists
    user = User.query.filter_by(username=username).first()
    
    if user:
        # Admin user exists - update password and ensure privileges
        print('✓ Admin user already exists.')
        print(f'  Username: {user.username}')
        print(f'  Email: {user.email}')
        
        # Update email and password
        user.email = email
        user.set_password(password)
        
        # Ensure admin flag is set
        user.is_admin = True
        
        # Ensure not marked as guest
        user.is_guest = False
        
        db.session.commit()
        print('✓ Admin privileges verified and password updated.')
        print(f'  Password: {password}')
        
    else:
        # Admin user doesn't exist - create it
        print('✓ Creating new admin user...')
        
        user = User(
            username=username,
            email=email,
            is_guest=False,
            is_admin=True
        )
        
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        print('✓ Admin user created successfully!')
        print(f'  Username: {username}')
        print(f'  Email: {email}')
        print(f'  Password: {password}')
        print()
        print('⚠ IMPORTANT: Please change your password after first login!')
        print('  Login URL: http://localhost:5000/login')

