from flask_login import LoginManager

# Shared LoginManager instance
login_manager = LoginManager()


def init_user_loader(login_mgr):
    """
    Register the user_loader callback with LoginManager.
    This callback is called by Flask-Login to load a user from the database by ID.
    
    Args:
        login_mgr: The LoginManager instance to register the callback with
    """
    @login_mgr.user_loader
    def load_user(user_id):
        """Load a user from the database by ID (called during session restoration)."""
        from models.registry import User
        return User.query.get(int(user_id))
