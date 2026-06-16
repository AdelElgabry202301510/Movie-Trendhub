from models.registry import Rating
from models import db
from datetime import datetime


def get_rating(user_id, movie_id):
    return Rating.query.filter_by(user_id=user_id, movie_id=movie_id).first()


def save_rating(user_id, movie_id, rating_value, movie_title):
    existing = get_rating(user_id, movie_id)
    if existing:
        existing.rating = float(rating_value)
        existing.updated_at = datetime.utcnow()
        db.session.commit()
        return existing
    rating = Rating(user_id=user_id, movie_id=movie_id, rating=float(rating_value), movie_title=movie_title)
    db.session.add(rating)
    db.session.commit()
    return rating


def delete_rating(user_id, movie_id):
    existing = get_rating(user_id, movie_id)
    if existing:
        db.session.delete(existing)
        db.session.commit()
    return existing
