# ============================================================================
# __INIT__.PY - Models Package Initialization
# ============================================================================
# This file initializes the models package and makes database models available.
# It creates the SQLAlchemy database instance and imports/exports all model factories.

# Import SQLAlchemy from Flask-SQLAlchemy extension
# SQLAlchemy is an ORM (Object-Relational Mapping) tool that lets us work with
# databases using Python objects instead of raw SQL queries
from flask_sqlalchemy import SQLAlchemy

# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

# Create and initialize the SQLAlchemy database instance
# db: This is the object we use throughout the app to interact with the database
# We create it here (not bound to Flask app yet), then initialize it in app.py
# This pattern helps avoid circular imports between models and app
db = SQLAlchemy()

# ============================================================================
# IMPORT BASEMODEL
# ============================================================================

# Import BaseModel from base.py
# BaseModel is the abstract base class that all our models inherit from
# It provides common columns (id, created_at, updated_at) to all models
from .base import BaseModel

# ============================================================================
# IMPORT MODEL FACTORIES
# ============================================================================

# Import factory functions that create database models dynamically
# We use factories (functions that return classes) instead of defining classes directly
# because we need to pass 'db' to each model when it's created
# This solves circular import issues and allows flexible model creation

# From user.py:
# - create_user_model: Factory function that creates the User model class
# - create_guest_user: Factory function that creates GuestUser instances
# - GuestUser: Class for guest/anonymous users
from .user import create_user_model, create_guest_user, GuestUser

# From watchlist.py:
# - create_watchlist_model: Factory function that creates the Watchlist model class
from .watchlist import create_watchlist_model

# From rating.py:
# - create_rating_model: Factory function that creates the Rating model class
from .rating import create_rating_model

# ============================================================================
# PUBLIC API
# ============================================================================

# __all__: Specifies what gets exported when someone does "from models import *"
# Only items in this list will be available when importing from this package
__all__ = [
	# 'db': The SQLAlchemy database instance for all database operations
	'db',
	
	# 'BaseModel': Abstract base class inherited by all model classes
	'BaseModel',
	
	# 'create_user_model': Factory function to create User model with database support
	'create_user_model',
	
	# 'create_guest_user': Factory function to create guest user instances
	'create_guest_user',
	'GuestUser',
	'create_watchlist_model',
	'create_rating_model'
]