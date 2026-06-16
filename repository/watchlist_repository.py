from models.registry import Watchlist
from models import db


def list_watchlist_for_user(user_id):
    return Watchlist.query.filter_by(user_id=user_id).all()


def add_watchlist_item(user_id, movie_id, movie_title, poster_path=''):
    item = Watchlist(user_id=user_id, movie_id=movie_id, movie_title=movie_title, poster_path=poster_path)
    db.session.add(item)
    db.session.commit()
    return item


def remove_watchlist_item(user_id, movie_id):
    item = Watchlist.query.filter_by(user_id=user_id, movie_id=movie_id).first()
    if item:
        db.session.delete(item)
        db.session.commit()
    return item
