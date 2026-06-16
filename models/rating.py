# ============================================================================
# RATING.PY - Rating Database Model
# ============================================================================
# This file defines the Rating model that stores user ratings for movies/shows.
# Users can rate movies on a scale of 1-5 stars.

# Import datetime to track when ratings were created and updated
from datetime import datetime

# ============================================================================
# CREATE_RATING_MODEL FUNCTION - Factory function to create Rating model
# ============================================================================
# Uses a factory function to dynamically create the model with database support.

def create_rating_model(db):
    """
    Dynamically create and return the Rating model class with database support.
    This is called from app.py after the database is initialized.
    
    Args:
        db: The SQLAlchemy database instance
        
    Returns:
        Rating: The Rating database model class
    """
    
    # ====================================================================
    # RATING CLASS - Represents user ratings for movies
    # ====================================================================
    # Each rating links a user to a movie with their 1-5 star rating.
    
    class Rating(db.Model):
        """
        Rating model representing user ratings for movies/shows.
        Each row stores one user's rating (1-5 stars) for one movie.
        """
        
        # __tablename__: Creates/uses a database table named 'ratings'
        __tablename__ = 'ratings'
        
        # ================================================================
        # DATABASE COLUMNS - Fields for rating entries
        # ================================================================
        
        # id: Unique identifier for each rating (PRIMARY KEY)
        # db.Integer: Stores whole numbers
        # primary_key=True: Makes this the unique ID for each row
        id = db.Column(db.Integer, primary_key=True)
        
        # user_id: ID of the user who created this rating
        # db.Integer: Stores whole numbers
        # db.ForeignKey('users.id'): Links to the 'id' column in 'users' table
        # nullable=False: user_id is required
        # index=True: Creates database index for faster lookups by user
        user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
        
        # movie_id: ID of the movie/show on TMDB (The Movie Database)
        # db.Integer: Stores whole numbers
        # nullable=False: Movie ID is required
        # index=True: Creates database index for faster movie lookups
        movie_id = db.Column(db.Integer, nullable=False, index=True)
        
        # rating: The user's star rating (1-5 or 1.0-5.0)
        # db.Float: Stores decimal numbers (allows ratings like 4.5)
        # nullable=False: A rating value is required
        rating = db.Column(db.Float, nullable=False)  # Rating from 1-5
        
        # movie_title: Title/name of the movie or TV show being rated
        # db.String(200): Stores text up to 200 characters
        # nullable=False: Title is required
        movie_title = db.Column(db.String(200), nullable=False)
        
        # poster_path: URL path to the movie's poster image
        # db.String(200): Stores text path (can be None if no poster available)
        poster_path = db.Column(db.String(200))
        
        # media_type: Type of content (movie, tv, or cartoon)
        # db.String(50): Stores content type
        # default='movie': Defaults to movie if not specified
        media_type = db.Column(db.String(50), default='movie')
        
        # created_at: Timestamp when the rating was given
        # db.DateTime: Stores date and time
        # default=datetime.utcnow: Automatically sets to current time when created
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        # updated_at: Timestamp when this rating was last modified
        # db.DateTime: Stores date and time
        # default=datetime.utcnow: Sets to current time when created
        # onupdate=datetime.utcnow: Automatically updates when record is modified
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        # ================================================================
        # TABLE CONSTRAINTS - Rules about data in this table
        # ================================================================
        
        # __table_args__: Tuple of additional constraints for this table
        # db.UniqueConstraint: Enforces that each combination must be unique
        # 'user_id', 'movie_id': Each user can only rate each movie once (no duplicates)
        # name='unique_user_movie_rating': Name of this constraint for reference
        __table_args__ = (db.UniqueConstraint('user_id', 'movie_id', name='unique_user_movie_rating'),)
        
        # ================================================================
        # CLASS CONSTANTS - Validation rules for ratings
        # ================================================================
        
        # MIN_RATING: Minimum allowed rating value (1.0 star)
        MIN_RATING = 1.0
        
        # MAX_RATING: Maximum allowed rating value (5.0 stars)
        MAX_RATING = 5.0
        
        # ================================================================
        # __REPR__ METHOD - String representation of rating
        # ================================================================
        def __repr__(self):
            """
            Return a string representation of this rating.
            Used for debugging when printing or logging rating objects.
            Example: <Rating user:3 movie:550 rating:4.5>
            """
            return f'<Rating user:{self.user_id} movie:{self.movie_id} rating:{self.rating}>'
        
        # ================================================================
        # TO_DICT METHOD - Convert rating to dictionary
        # ================================================================
        def to_dict(self):
            """
            Convert this rating to a dictionary format.
            Useful for returning rating data as JSON or for easy data manipulation.
            
            Returns:
                Dictionary with id, user_id, movie_id, rating, movie_title, created_at
            """
            return {
                # id: Unique ID of this rating entry
                'id': self.id,
                
                # user_id: ID of the user who gave the rating
                'user_id': self.user_id,
                
                # movie_id: ID of the movie/show being rated
                'movie_id': self.movie_id,
                
                # rating: The star rating (1.0 to 5.0)
                'rating': self.rating,
                
                # movie_title: Display name of the movie/show
                'movie_title': self.movie_title,
                
                # created_at: When the rating was given (ISO format)
                # .isoformat(): Converts datetime to ISO format string like "2025-12-06T10:30:00"
                # if self.created_at else None: Use timestamp if exists, None otherwise
                'created_at': self.created_at.isoformat() if self.created_at else None
            }
        
        # ================================================================
        # VALIDATE_RATING CLASS METHOD - Check if rating is valid (1-5)
        # ================================================================
        @classmethod
        def validate_rating(cls, rating):
            """
            Validate that a rating value is between 1 and 5 stars.
            Used to check user input before saving to database.
            
            Args:
                rating: The rating value to validate (can be string, int, or float)
                
            Returns:
                True if rating is valid (1-5), False otherwise
            """
            try:
                # Convert rating to float (handles strings like "4.5", integers like 4, etc.)
                rating_float = float(rating)
                
                # Check if the rating is between MIN_RATING and MAX_RATING (inclusive)
                # Returns True if valid, False if out of range
                return cls.MIN_RATING <= rating_float <= cls.MAX_RATING
            except (ValueError, TypeError):
                # If conversion to float fails or other error occurs, rating is invalid
                # ValueError: If input can't be converted to float (e.g., "abc")
                # TypeError: If input type doesn't support conversion
                return False
    
    # Return the Rating model class to be used in the application
    return Rating