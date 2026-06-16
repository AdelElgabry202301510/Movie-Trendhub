# ============================================================================
# CONFIG.PY - Configuration file for the Movie Hub Flask Application
# ============================================================================
# This file contains all the configuration settings needed to run the app.
# It loads environment variables from a .env file and provides default values.

# Import the 'os' module to access environment variables from the system
import os

# Import load_dotenv function to read environment variables from a .env file
from dotenv import load_dotenv

# Load environment variables from the .env file in the project root directory
# This allows us to store sensitive information (like API keys) securely
load_dotenv()

# ============================================================================
# CONFIG CLASS - Main configuration object
# ============================================================================
# This class stores all configuration settings as class variables.
# Flask will use these settings to configure the application.

class Config:
    # SECRET_KEY: Used by Flask to securely sign cookies and sessions
    # It reads from .env file, or uses a default value for development
    # WARNING: Change this to a strong random string in production!
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # TMDB_API_KEY: The API key needed to fetch movie data from The Movie Database
    # This is loaded from environment variable, defaults to empty string if not set
    TMDB_API_KEY = os.getenv('TMDB_API_KEY', '')
    
    # SQLALCHEMY_DATABASE_URI: Tells SQLAlchemy where the database is located
    # Reads from DATABASE_URL environment variable, or creates SQLite database at project root
    # SQLite is a simple file-based database stored in 'database.db' file
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///database.db')
    
    # SQLALCHEMY_TRACK_MODIFICATIONS: Set to False to improve performance
    # Disables SQLAlchemy's feature of tracking object modifications (not needed for this project)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # TMDB_BASE_URL: The base URL for all API requests to The Movie Database API
    # All movie/TV show requests will be made to URLs starting with this base URL
    TMDB_BASE_URL = 'https://api.themoviedb.org/3'
    
    # ========================================================================
    # VALIDATE METHOD - Checks if configuration is valid before running the app
    # ========================================================================
    @classmethod
    def validate(cls):
        # This method checks if the TMDB_API_KEY is set
        # If TMDB_API_KEY is missing, raise an error (stop the app from starting)
        if not cls.TMDB_API_KEY:
            raise ValueError("TMDB_API_KEY is not set in .env file!")