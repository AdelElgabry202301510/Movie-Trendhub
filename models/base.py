# ============================================================================
# BASE.PY - Base Model Class for Database Models
# ============================================================================
# This file defines the BaseModel class that all other database models inherit from.
# It provides common columns (id, created_at, updated_at) to all models.

# Import datetime module to track when records are created and updated
from datetime import datetime

# Import db from the models package (defined in models/__init__.py)
# db is the SQLAlchemy database instance that handles all database operations
from . import db

# ============================================================================
# BASEMODEL CLASS - Abstract base class for all database models
# ============================================================================
# __abstract__ = True means this class won't create its own database table
# Instead, it provides common columns to all classes that inherit from it

class BaseModel(db.Model):
    """
    Base model with common columns that all other models will inherit
    Provides id (primary key), created_at (timestamp), and updated_at (timestamp)
    """
    
    # Tell SQLAlchemy this is an abstract class (not a real table)
    # Subclasses that inherit from this will have their own tables
    __abstract__ = True
    
    # id: Primary key column - uniquely identifies each record in the database
    # db.Integer: The column stores integer values
    # primary_key=True: Makes this the unique identifier for each row
    id = db.Column(db.Integer, primary_key=True)
    
    # created_at: Timestamp column that records when the record was created
    # db.DateTime: Stores date and time values
    # default=datetime.utcnow: Automatically sets current time when record is created
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # updated_at: Timestamp column that tracks when the record was last modified
    # db.DateTime: Stores date and time values
    # default=datetime.utcnow: Sets current time when record is created
    # onupdate=datetime.utcnow: Automatically updates this timestamp whenever record is modified
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # ========================================================================
    # TO_DICT METHOD - Converts database object to Python dictionary
    # ========================================================================
    def to_dict(self):
        """
        Convert model object to a dictionary format
        Useful for returning data as JSON or for easier data manipulation
        Returns: Dictionary with id, created_at, and updated_at as ISO format strings
        """
        return {
            # 'id': Include the record's unique identifier
            'id': self.id,
            
            # 'created_at': Convert timestamp to ISO format string (or None if not set)
            # isoformat() converts datetime to a standardized string format like '2025-12-06T10:30:45'
            'created_at': self.created_at.isoformat() if self.created_at else None,
            
            # 'updated_at': Convert timestamp to ISO format string (or None if not set)
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }