"""
Minimal app factory. This file now creates the Flask application,
initializes shared extensions and registers controller blueprints.
The old monolithic routes were moved into `controllers/`.
"""

from flask import Flask
from config import Config

# models package holds the shared SQLAlchemy instance
from models import db as database

# Import registry so model classes are created exactly once
from models import registry  # noqa: F401

from extensions import login_manager, init_user_loader

# Register blueprints (controllers)
from controllers.auth import auth_bp
from controllers.main import main_bp

# Export common names for existing scripts/tests that expected them
from models import db
from models.registry import User, Watchlist, Rating

def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)
    config_object.validate()

    # Initialize database (singleton defined in models.__init__)
    database.init_app(app)

    # Initialize login manager
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    # Register user_loader callback (loads user from DB by ID)
    init_user_loader(login_manager)


    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)

    # Create tables if they don't exist
    with app.app_context():
        database.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
else:
    # Create a module-level app for compatibility (tests or scripts that import `app`)
    app = create_app()



# All route implementations have been moved into the `controllers/` package.
# Blueprints are registered in `create_app()` and contain the app routes.
# See `controllers/auth.py` and `controllers/main.py` for routing and handlers.