from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime
import uuid

from models import db
from models.registry import User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/guest')
def guest_login():
    try:
        guest_id = str(uuid.uuid4())[:8]
        guest_username = f"Guest_{guest_id}"
        guest_email = f"guest_{guest_id}@moviehub.com"

        guest = User.query.filter_by(username=guest_username, is_guest=True).first()
        if not guest:
            guest = User(username=guest_username, email=guest_email, is_guest=True)
            guest.set_password('guest_password')
            db.session.add(guest)
            db.session.commit()

        guest.last_login = datetime.utcnow()
        db.session.commit()

        login_user(guest)
        flash(f'Welcome, {guest_username}! You are browsing as a guest.', 'info')
        return redirect(url_for('main.index'))
    except Exception as e:
        print(f"Error creating guest user: {e}")
        flash('Error creating guest session', 'danger')
        return redirect(url_for('main.index'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        identifier = request.form.get('identifier')
        password = request.form.get('password')

        user = User.query.filter((User.email == identifier) | (User.username == identifier)).first()
        if user and user.check_password(password):
            login_user(user, remember=True)
            user.last_login = datetime.utcnow()
            db.session.commit()
            flash('Login successful!', 'success')
            return redirect(url_for('main.index'))
        else:
            flash('Invalid email/username or password', 'danger')

    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        admin_code = request.form.get('admin_code', '').strip()
        is_admin = admin_code == '5550012'

        errors = []
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters')
        if not email or '@' not in email:
            errors.append('Valid email is required')
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters')
        if password != confirm_password:
            errors.append('Passwords do not match')
        if User.query.filter_by(username=username).first():
            errors.append('Username already exists')
        if User.query.filter_by(email=email).first():
            errors.append('Email already exists')

        if errors:
            for error in errors:
                flash(error, 'danger')
        else:
            user = User(username=username, email=email)
            user.is_admin = is_admin
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            if is_admin:
                flash(f'Registration successful! Welcome, Admin {username}!', 'success')
            else:
                flash('Registration successful! Please login.', 'success')
            return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))
