# ============================================================================
# USER.PY - User Database Model and Related Functions
# ============================================================================
# This file defines the User model (for registered users) and GuestUser class.
# It includes functions to create users, handle passwords, and manage user data.

# Import UserMixin from Flask-Login to handle user authentication
# UserMixin provides is_authenticated, is_active, is_anonymous, get_id() methods
from flask_login import UserMixin, AnonymousUserMixin

# Import password security functions from werkzeug
# generate_password_hash: Encrypts passwords so they're not stored in plain text
# check_password_hash: Verifies that a plain text password matches the stored hash
from werkzeug.security import generate_password_hash, check_password_hash

# Import datetime module to track when users join and last login
from datetime import datetime

# ============================================================================
# PLACEHOLDER USER CLASS - Temporary, not used directly
# ============================================================================
# This class is a placeholder. The real User model is created dynamically
# in the create_user_model() function below to avoid circular import issues.

class User(UserMixin):
    """
    Placeholder User class - not used directly in the app.
    The actual User model is created dynamically with database support.
    """
    # Empty class - will be replaced by the dynamically created User in app.py
    pass

# ============================================================================
# GUESTUSER CLASS - For anonymous/guest users browsing the site
# ============================================================================
# Guest users can browse content but can't save watchlists or ratings.
# They're identified as guests so the app behaves differently for them.

class GuestUser(AnonymousUserMixin):
    """
    Guest user class for anonymous/guest users browsing without logging in.
    Implements all user properties but marks them as guests and unauthenticated.
    """
    
    # id: Guest users have no database ID (set to None)
    id = None
    
    # username: Display name for guest users
    username = "Guest"
    
    # email: Guest users have no email address
    email = None
    
    # is_guest: Boolean flag marking this as a guest user (True = this is a guest)
    is_guest = True
    
    # is_authenticated: False because guests are not logged-in users
    is_authenticated = False
    
    # is_active: False because guest status is temporary
    is_active = False
    
    # is_anonymous: True because guests are anonymous/not identified users
    is_anonymous = True
    
    # ========================================================================
    # GET_ID METHOD - Returns user ID (returns None for guests)
    # ========================================================================
    def get_id(self):
        """
        Return the user ID as a string.
        Flask-Login calls this to identify the user in sessions.
        For guests, returns None since they have no database record.
        """
        return None

# ============================================================================
# CREATE_USER_MODEL FUNCTION - Factory function to create User model dynamically
# ============================================================================
# We use a factory function instead of defining User directly to avoid
# circular imports. The db object is passed in when needed.

def create_user_model(db):
    """
    Dynamically create and return the User model class with database support.
    This is called from app.py after the database is initialized.
    
    Args:
        db: The SQLAlchemy database instance
        
    Returns:
        User: The User database model class ready to use
    """
    
    # ====================================================================
    # USER CLASS - Represents registered users in the database
    # ====================================================================
    # Inherits from UserMixin (Flask-Login support) and db.Model (database support)
    
    class User(UserMixin, db.Model):
        """
        User model representing registered users in the system.
        Stores user login information, preferences, and relationships to watchlists and ratings.
        """
        
        # __tablename__: Tells SQLAlchemy to create/use a table named 'users' in the database
        __tablename__ = 'users'
        
        # ================================================================
        # DATABASE COLUMNS - Fields that will be stored for each user
        # ================================================================
        
        # id: Unique identifier for each user (PRIMARY KEY)
        # db.Integer: Stores whole numbers
        # primary_key=True: Makes this the unique ID for each user row
        id = db.Column(db.Integer, primary_key=True)
        
        # username: The name user logs in with (must be unique, can't have duplicates)
        # db.String(80): Stores text up to 80 characters
        # unique=True: Ensures no two users have the same username
        # nullable=False: Username is required (can't be empty)
        # index=True: Creates a database index for faster username lookups
        username = db.Column(db.String(80), unique=True, nullable=False, index=True)
        
        # email: User's email address (must be unique)
        # db.String(120): Stores text up to 120 characters
        # unique=True: Each user must have a different email
        # nullable=False: Email is required
        # index=True: Creates a database index for faster email lookups
        email = db.Column(db.String(120), unique=True, nullable=False, index=True)
        
        # password_hash: Encrypted (hashed) version of the user's password
        # db.String(200): Stores encrypted text (hashes are longer than plain passwords)
        # nullable=False: Password is required
        # NOTE: Never store plain text passwords! Always hash them for security.
        password_hash = db.Column(db.String(200), nullable=False)
        
        # is_guest: Boolean flag to mark if this is a guest account
        # db.Boolean: Stores True/False values
        # default=False: Regular users have is_guest=False (only guest accounts have True)
        # nullable=False: This field must always have a value
        is_guest = db.Column(db.Boolean, default=False, nullable=False)
        
        # is_admin: Boolean flag to mark if this user has admin privileges
        # db.Boolean: Stores True/False values
        # default=False: Regular users have is_admin=False (only admin users have True)
        # nullable=False: This field must always have a value
        # Admin users have full control over the database and can manage other users
        is_admin = db.Column(db.Boolean, default=False, nullable=False)
        
        # last_login: Timestamp of when user last logged in
        # db.DateTime: Stores date and time information
        # No default value - will be None until user logs in
        last_login = db.Column(db.DateTime)
        
        # created_at: Timestamp of when the user registered
        # db.DateTime: Stores date and time
        # default=datetime.utcnow: Automatically sets to current time when user created
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        # updated_at: Timestamp of when user record was last modified
        # db.DateTime: Stores date and time
        # default=datetime.utcnow: Sets to current time when record created
        # onupdate=datetime.utcnow: Automatically updates to current time when record modified
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        # ================================================================
        # RELATIONSHIPS - Connections to other tables
        # ================================================================
        # These create links to the user's watchlist items and movie ratings
        
        # watchlist_items: One-to-many relationship to Watchlist table
        # 'Watchlist': References the Watchlist model class
        # backref='user': Creates a reverse link from Watchlist objects back to User
        # lazy=True: Load watchlist items on demand (when accessed, not automatically)
        # cascade='all, delete-orphan': If user deleted, delete their watchlist items too
        watchlist_items = db.relationship('Watchlist', backref='user', 
                                          lazy=True, cascade='all, delete-orphan')
        
        # ratings: One-to-many relationship to Rating table
        # 'Rating': References the Rating model class
        # backref='user': Creates a reverse link from Rating objects back to User
        # lazy=True: Load ratings on demand
        # cascade='all, delete-orphan': If user deleted, delete their ratings too
        ratings = db.relationship('Rating', backref='user', 
                                  lazy=True, cascade='all, delete-orphan')
        
        # ================================================================
        # __REPR__ METHOD - String representation of user object
        # ================================================================
        def __repr__(self):
            """
            Return a string representation of this user object.
            Used for debugging when printing or logging user objects.
            Example: <User john_doe>
            """
            return f'<User {self.username}>'
        
        # ================================================================
        # SET_PASSWORD METHOD - Securely hash and store password
        # ================================================================
        def set_password(self, password):
            """
            Hash the password and store the hash in password_hash column.
            This is called when user registers or changes their password.
            Never stores the actual password - only the hash!
            
            Args:
                password: Plain text password entered by user
            """
            # generate_password_hash encrypts the password using a secure algorithm
            # Stores the hashed version so we can't reverse it to get original password
            self.password_hash = generate_password_hash(password)
        
        # ================================================================
        # CHECK_PASSWORD METHOD - Verify password during login
        # ================================================================
        def check_password(self, password):
            """
            Check if the provided password matches the stored hash.
            Called during login to verify user credentials.
            
            Args:
                password: Plain text password entered by user
                
            Returns:
                True if password matches the hash, False otherwise
            """
            # check_password_hash compares plain text password to stored hash
            # Returns True only if they match (without revealing the actual password)
            return check_password_hash(self.password_hash, password)
        
        # ================================================================
        # GET_RATING_FOR_MOVIE METHOD - Get user's rating for a movie
        # ================================================================
        def get_rating_for_movie(self, movie_id):
            """
            Retrieve the user's rating (1-5 stars) for a specific movie.
            
            Args:
                movie_id: TMDB movie ID to look up rating for
                
            Returns:
                Integer rating (1-5) if user rated this movie, None otherwise
            """
            # Import Rating model dynamically to avoid circular imports
            from models.rating import create_rating_model
            
            # Create the Rating model with database support
            Rating = create_rating_model(db)
            
            # Query the Rating table to find a rating matching this user and movie
            # .filter_by(): Search for rows matching the criteria
            # .first(): Return only the first match (or None if no match found)
            rating = Rating.query.filter_by(user_id=self.id, movie_id=movie_id).first()
            
            # Return the rating value if found, otherwise return None
            return rating.rating if rating else None
        
        # ================================================================
        # GET_RECENT_WATCHLIST METHOD - Get user's recently added watchlist items
        # ================================================================
        def get_recent_watchlist(self, limit=5):
            """
            Get the user's most recently added watchlist items.
            By default returns the 5 most recent items.
            
            Args:
                limit: Maximum number of items to return (default 5)
                
            Returns:
                List of Watchlist objects sorted by newest first
            """
            # Import Watchlist model dynamically
            from models.watchlist import create_watchlist_model
            
            # Create the Watchlist model with database support
            Watchlist = create_watchlist_model(db)
            
            # Query and return the user's watchlist items
            # .filter_by(user_id=self.id): Only items for this user
            # .order_by(Watchlist.created_at.desc()): Sort by creation date, newest first
            # .limit(limit): Return only the specified number of items
            # .all(): Return all matching items as a list
            return Watchlist.query.filter_by(user_id=self.id)\
                .order_by(Watchlist.created_at.desc())\
                .limit(limit).all()
        
        # ================================================================
        # GET_STATS METHOD - Calculate user statistics
        # ================================================================
        def get_stats(self):
            """
            Calculate and return statistics about the user's activity.
            Includes watchlist count, ratings count, and member date.
            
            Returns:
                Dictionary with keys: watchlist_count, ratings_count, member_since
            """
            # Import model factories dynamically to avoid circular imports
            from models.watchlist import create_watchlist_model
            from models.rating import create_rating_model
            
            # Create model classes with database support
            Watchlist = create_watchlist_model(db)
            Rating = create_rating_model(db)
            
            # Return a dictionary of statistics
            return {
                # watchlist_count: Total number of movies/shows in user's watchlist
                # .count(): Returns the number of matching records
                'watchlist_count': Watchlist.query.filter_by(user_id=self.id).count(),
                
                # ratings_count: Total number of movies/shows user has rated
                'ratings_count': Rating.query.filter_by(user_id=self.id).count(),
                
                # member_since: Date when user registered (formatted as "Month Year")
                # .strftime('%B %Y'): Formats date as "December 2025"
                # if self.created_at else 'Recently': Use formatted date or "Recently" if missing
                'member_since': self.created_at.strftime('%B %Y') if self.created_at else 'Recently'
            }
        
        # ================================================================
        # TO_DICT METHOD - Convert user object to dictionary
        # ================================================================
        def to_dict(self):
            """
            Convert this user object to a dictionary format.
            Useful for returning user data as JSON or API responses.
            
            Returns:
                Dictionary with user id, username, email, is_guest, created_at, last_login
            """
            return {
                # id: User's unique database ID
                'id': self.id,
                
                # username: User's login name
                'username': self.username,
                
                # email: Show email for regular users, "Guest User" for guests
                'email': self.email if not self.is_guest else 'Guest User',
                
                # is_guest: Boolean flag indicating if this is a guest account
                'is_guest': self.is_guest,
                
                # created_at: Registration timestamp in ISO format (YYYY-MM-DDTHH:MM:SS)
                # .isoformat(): Converts datetime to ISO format string
                # if self.created_at else None: Use date if exists, None otherwise
                'created_at': self.created_at.isoformat() if self.created_at else None,
                
                # last_login: Last login timestamp in ISO format (or None if never logged in)
                'last_login': self.last_login.isoformat() if self.last_login else None
            }
    
    # Return the User class to be used in the application
    return User

# ============================================================================
# CREATE_GUEST_USER FUNCTION - Factory function to create guest user instances
# ============================================================================

def create_guest_user():
    """
    Create and return a new GuestUser instance.
    Guest users are temporary anonymous users who can browse but not save data.
    
    Returns:
        GuestUser: A guest user object
    """
    # Create and return a new GuestUser instance
    return GuestUser()