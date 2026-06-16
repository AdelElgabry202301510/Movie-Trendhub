# ============================================================================
# WATCHLIST.PY - Watchlist Database Model
# ============================================================================
# This file defines the Watchlist model that stores movies/shows users want to watch.
# Each watchlist item links a user to a movie they've added to their "to watch" list.

# Import datetime to track when items are added to watchlist
from datetime import datetime

# ============================================================================
# CREATE_WATCHLIST_MODEL FUNCTION - Factory function to create Watchlist model
# ============================================================================
# Uses a factory function to dynamically create the model with database support.

def create_watchlist_model(db):
    """
    Dynamically create and return the Watchlist model class with database support.
    This is called from app.py after the database is initialized.
    
    Args:
        db: The SQLAlchemy database instance
        
    Returns:
        Watchlist: The Watchlist database model class
    """
    
    # ====================================================================
    # WATCHLIST CLASS - Represents items in user's watchlist
    # ====================================================================
    # A watchlist item is when a user adds a movie/show to their "to watch" list.
    
    class Watchlist(db.Model):
        """
        Watchlist model representing movies/shows users want to watch.
        Each row links a user to a movie they've bookmarked.
        """
        
        # __tablename__: Creates/uses a database table named 'watchlist'
        __tablename__ = 'watchlist'
        
        # ================================================================
        # DATABASE COLUMNS - Fields for watchlist entries
        # ================================================================
        
        # id: Unique identifier for each watchlist entry (PRIMARY KEY)
        # db.Integer: Stores whole numbers
        # primary_key=True: Makes this the unique ID for each row
        id = db.Column(db.Integer, primary_key=True)
        
        # user_id: ID of the user who added this movie to their watchlist
        # db.Integer: Stores whole numbers
        # db.ForeignKey('users.id'): Links to the 'id' column in 'users' table
        # nullable=False: user_id is required (can't have orphan watchlist items)
        # index=True: Creates database index for faster lookups by user
        user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
        
        # movie_id: ID of the movie/show on TMDB (The Movie Database)
        # db.Integer: Stores whole numbers
        # nullable=False: Movie ID is required
        # index=True: Creates database index for faster movie lookups
        movie_id = db.Column(db.Integer, nullable=False, index=True)
        
        # movie_title: Title/name of the movie or TV show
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
        
        # created_at: Timestamp when the movie was added to watchlist
        # db.DateTime: Stores date and time
        # default=datetime.utcnow: Automatically sets to current time when created
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        # updated_at: Timestamp when this watchlist item was last updated
        # db.DateTime: Stores date and time
        # default=datetime.utcnow: Sets to current time when created
        # onupdate=datetime.utcnow: Automatically updates when record is modified
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        # ================================================================
        # TABLE CONSTRAINTS - Rules about data in this table
        # ================================================================
        
        # __table_args__: Tuple of additional constraints for this table
        # db.UniqueConstraint: Enforces that each combination must be unique
        # 'user_id', 'movie_id', 'media_type': Same user can't add same movie/show (by id+type) twice
        # name='unique_user_movie_type': Name of this constraint for reference
        __table_args__ = (db.UniqueConstraint('user_id', 'movie_id', 'media_type', name='unique_user_movie_type'),)
        
        # ================================================================
        # __REPR__ METHOD - String representation of watchlist item
        # ================================================================
        def __repr__(self):
            """
            Return a string representation of this watchlist item.
            Used for debugging when printing or logging watchlist items.
            Example: <Watchlist user:5 movie:550>
            """
            return f'<Watchlist user:{self.user_id} movie:{self.movie_id}>'
        
        # ================================================================
        # TO_DICT METHOD - Convert watchlist item to dictionary
        # ================================================================
        def to_dict(self):
            """
            Convert this watchlist item to a dictionary format.
            Useful for returning watchlist data as JSON or for easy manipulation.
            
            Returns:
                Dictionary with id, user_id, movie_id, movie_title, poster_path, added_at
            """
            return {
                # id: Unique ID of this watchlist entry
                'id': self.id,
                
                # user_id: ID of the user who added it
                'user_id': self.user_id,
                
                # movie_id: ID of the movie/show on TMDB
                'movie_id': self.movie_id,
                
                # movie_title: Display name of the movie/show
                'movie_title': self.movie_title,
                
                # poster_path: URL path to the poster image
                'poster_path': self.poster_path,
                'media_type': self.media_type,
                
                # added_at: When the movie was added to watchlist (ISO format)
                # .isoformat(): Converts datetime to ISO format string like "2025-12-06T10:30:00"
                # if self.created_at else None: Use timestamp if exists, None otherwise
                'added_at': self.created_at.isoformat() if self.created_at else None
            }
    
    # Return the Watchlist model class to be used in the application
    return Watchlist