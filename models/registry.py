"""
Create model classes exactly once using the shared `models.db` SQLAlchemy instance.
Other modules should import User, Watchlist, Rating from this registry.
"""

from . import db
from .user import create_user_model
from .watchlist import create_watchlist_model
from .rating import create_rating_model

# Create the concrete model classes bound to the shared `db` instance
User = create_user_model(db)
Watchlist = create_watchlist_model(db)
Rating = create_rating_model(db)

__all__ = ["User", "Watchlist", "Rating"]
