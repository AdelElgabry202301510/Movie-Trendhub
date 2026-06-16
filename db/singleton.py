# Small helper to expose the DB singleton under a db package
from models import db as db

__all__ = ['db']
