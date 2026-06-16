from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required
import requests
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from config import Config
from models import db
from models.registry import User, Watchlist, Rating

main_bp = Blueprint('main', __name__)


# Small local fallback dataset used when TMDB requests fail or API key missing
SAMPLE_MOVIES = [
    {
        'id': 1,
        'title': 'Sample Movie A',
        'poster_path': None,
        'vote_average': 7.5,
        'release_date': '2022-01-01',
        'media_type': 'movie',
        'overview': 'An exciting sample movie about heroism and adventure.'
    },
    {
        'id': 2,
        'title': 'Sample Movie B',
        'poster_path': None,
        'vote_average': 6.8,
        'release_date': '2021-05-12',
        'media_type': 'movie',
        'overview': 'A touching drama showcasing human relationships.'
    },
    {
        'id': 3,
        'title': 'Sample Show C',
        'poster_path': None,
        'vote_average': 8.1,
        'release_date': '2020-09-20',
        'media_type': 'tv',
        'overview': 'A serialized show with thrilling plot twists.'
    },
    {
        'id': 4,
        'title': 'Sample Cartoon D',
        'poster_path': None,
        'vote_average': 7.0,
        'release_date': '2019-03-15',
        'media_type': 'cartoon',
        'overview': 'A fun animated series for all ages.'
    },
    {
        'id': 5,
        'title': 'Sample Movie E',
        'poster_path': None,
        'vote_average': 5.9,
        'release_date': '2018-11-02',
        'media_type': 'movie',
        'overview': 'An indie film with a unique visual style.'
    },
    {
        'id': 6,
        'title': 'Sample Show F',
        'poster_path': None,
        'vote_average': 8.4,
        'release_date': '2023-06-30',
        'media_type': 'tv',
        'overview': 'A critically acclaimed series about society.'
    },
]


# Helper functions

def get_poster_url(poster_path, size='w300'):
    if poster_path:
        return f"https://image.tmdb.org/t/p/{size}{poster_path}"
    return None


def get_backdrop_url(backdrop_path, size='w780'):
    if backdrop_path:
        return f"https://image.tmdb.org/t/p/{size}{backdrop_path}"
    return None


def get_user_rating(movie_id, media_type='movie'):
    if current_user.is_authenticated and hasattr(current_user, 'is_guest') and not current_user.is_guest:
        rating = Rating.query.filter_by(user_id=current_user.id, movie_id=movie_id, media_type=media_type).first()
        return rating.rating if rating else None
    return None


def get_average_rating(movie_id, media_type='movie'):
    ratings = Rating.query.filter_by(movie_id=movie_id, media_type=media_type).all()
    if ratings:
        total = sum(r.rating for r in ratings)
        return round(total / len(ratings), 1)
    return None


def get_rating_count(movie_id, media_type='movie'):
    return Rating.query.filter_by(movie_id=movie_id, media_type=media_type).count()


def get_user_watchlist_status(movie_id, media_type='movie'):
    if current_user.is_authenticated:
        return Watchlist.query.filter_by(user_id=current_user.id, movie_id=movie_id, media_type=media_type).first() is not None
    return False


# Ensure movie dicts have expected keys used by templates
def normalize_movie(m):
    if not isinstance(m, dict):
        return m
    m.setdefault('overview', '')
    # TMDB sometimes uses 'name' for tv shows; ensure 'title' exists
    if 'title' not in m or not m.get('title'):
        m['title'] = m.get('name') or ''
    # poster_path may be None - keep as is; templates handle missing posters
    m.setdefault('poster_path', None)
    # ensure id exists
    m.setdefault('id', m.get('movie_id') or m.get('id'))
    return m


@main_bp.route('/')
def index():
    try:
        if not Config.TMDB_API_KEY:
            flash('TMDB API key is not configured', 'danger')
            return render_template('index.html', trending=[], popular=[], top_rated=[], now_playing=[], user_ratings={}, get_poster_url=get_poster_url, get_user_rating=get_user_rating)

        trending_response = requests.get(f"{Config.TMDB_BASE_URL}/trending/movie/week", params={"api_key": Config.TMDB_API_KEY})
        trending_movies = trending_response.json().get('results', [])[:8]
        for m in trending_movies:
            m['media_type'] = 'movie'
            normalize_movie(m)

        popular_response = requests.get(f"{Config.TMDB_BASE_URL}/movie/popular", params={"api_key": Config.TMDB_API_KEY})
        popular_movies = popular_response.json().get('results', [])[:5]
        for m in popular_movies:
            m['media_type'] = 'movie'
            normalize_movie(m)

        top_rated_response = requests.get(f"{Config.TMDB_BASE_URL}/movie/top_rated", params={"api_key": Config.TMDB_API_KEY})
        top_rated = top_rated_response.json().get('results', [])[:10]
        for m in top_rated:
            m['media_type'] = 'movie'
            normalize_movie(m)

        now_playing_response = requests.get(f"{Config.TMDB_BASE_URL}/movie/now_playing", params={"api_key": Config.TMDB_API_KEY})
        now_playing = now_playing_response.json().get('results', [])[:3]
        for m in now_playing:
            m['media_type'] = 'movie'
            normalize_movie(m)

        user_ratings = {}
        if current_user.is_authenticated and hasattr(current_user, 'is_guest') and not current_user.is_guest:
            for movie_list in [trending_movies, popular_movies, top_rated, now_playing]:
                for movie in movie_list:
                    rating = get_user_rating(movie['id'], movie.get('media_type','movie'))
                    if rating:
                        user_ratings[movie['id']] = rating

        return render_template('index.html', trending=trending_movies, popular=popular_movies, top_rated=top_rated, now_playing=now_playing, user_ratings=user_ratings, get_poster_url=get_poster_url, get_average_rating=get_average_rating, get_rating_count=get_rating_count, get_user_rating=get_user_rating)
    except Exception as e:
        print(f"Error fetching TMDB data: {e}")
        flash('TMDB unavailable — showing sample data', 'warning')
        trending_movies = SAMPLE_MOVIES[:8]
        popular_movies = SAMPLE_MOVIES[:5]
        top_rated = SAMPLE_MOVIES[:10]
        now_playing = SAMPLE_MOVIES[:3]
        user_ratings = {}
        return render_template('index.html', trending=trending_movies, popular=popular_movies, top_rated=top_rated, now_playing=now_playing, user_ratings=user_ratings, get_poster_url=get_poster_url, get_average_rating=get_average_rating, get_rating_count=get_rating_count, get_user_rating=get_user_rating)


@main_bp.route('/movies')
def movies():
    page = request.args.get('page', 1, type=int)
    media_type = request.args.get('type', 'all').lower()
    # Sorting: field can be 'popularity', 'rating', 'release_date', or 'title'
    sort_field = request.args.get('sort', 'popularity')
    sort_order = request.args.get('order', 'desc')
    if media_type not in ['all', 'movie', 'tv', 'cartoon']:
        media_type = 'all'

    movies_list = []
    try:
        if not Config.TMDB_API_KEY:
            flash('TMDB API key is not configured', 'danger')
        else:
            if media_type == 'all':
                resp_movies = requests.get(f"{Config.TMDB_BASE_URL}/movie/popular", params={"api_key": Config.TMDB_API_KEY, "page": page})
                resp_tv = requests.get(f"{Config.TMDB_BASE_URL}/tv/popular", params={"api_key": Config.TMDB_API_KEY, "page": page})
                movies_list = resp_movies.json().get('results', [])
                tv_shows = resp_tv.json().get('results', [])
                for movie in movies_list:
                    movie['media_type'] = 'movie'
                    normalize_movie(movie)
                for show in tv_shows:
                    show['media_type'] = 'tv'
                    show['title'] = show.get('name', show.get('title', 'Unknown'))
                    normalize_movie(show)
                movies_list.extend(tv_shows)
                # default sorting for mixed lists
                reverse = True if sort_order == 'desc' else False
                if sort_field == 'rating':
                    movies_list.sort(key=lambda x: x.get('vote_average', 0) or 0, reverse=reverse)
                elif sort_field == 'release_date':
                    def _date_key(item):
                        d = item.get('release_date') or item.get('first_air_date') or ''
                        try:
                            return datetime.strptime(d, '%Y-%m-%d') if d else datetime.min
                        except Exception:
                            return datetime.min
                    movies_list.sort(key=_date_key, reverse=reverse)
                elif sort_field == 'title':
                    movies_list.sort(key=lambda x: (x.get('title') or '').lower(), reverse=reverse)
                else:
                    movies_list.sort(key=lambda x: x.get('popularity', 0), reverse=reverse)
            elif media_type == 'movie':
                resp = requests.get(f"{Config.TMDB_BASE_URL}/movie/popular", params={"api_key": Config.TMDB_API_KEY, "page": page})
                movies_list = resp.json().get('results', [])
                for movie in movies_list:
                    movie['media_type'] = 'movie'
                    normalize_movie(movie)
            elif media_type == 'tv':
                resp = requests.get(f"{Config.TMDB_BASE_URL}/tv/popular", params={"api_key": Config.TMDB_API_KEY, "page": page})
                tv_shows = resp.json().get('results', [])
                for show in tv_shows:
                    show['media_type'] = 'tv'
                    show['title'] = show.get('name', show.get('title', 'Unknown'))
                    normalize_movie(show)
                movies_list = tv_shows
            elif media_type == 'cartoon':
                resp = requests.get(f"{Config.TMDB_BASE_URL}/discover/tv", params={"api_key": Config.TMDB_API_KEY, "page": page, "with_genres": "16"})
                cartoons = resp.json().get('results', [])
                for cartoon in cartoons:
                    cartoon['media_type'] = 'cartoon'
                    cartoon['title'] = cartoon.get('name', cartoon.get('title', 'Unknown'))
                    normalize_movie(cartoon)
                movies_list = cartoons
            
                # apply sorting for single-type lists (movie, tv, cartoon)
                if media_type in ['movie', 'tv', 'cartoon']:
                    reverse = True if sort_order == 'desc' else False
                    if sort_field == 'rating':
                        movies_list.sort(key=lambda x: x.get('vote_average', 0) or 0, reverse=reverse)
                    elif sort_field == 'release_date':
                        def _date_key(item):
                            d = item.get('release_date') or item.get('first_air_date') or ''
                            try:
                                return datetime.strptime(d, '%Y-%m-%d') if d else datetime.min
                            except Exception:
                                return datetime.min
                        movies_list.sort(key=_date_key, reverse=reverse)
                    elif sort_field == 'title':
                        movies_list.sort(key=lambda x: (x.get('title') or '').lower(), reverse=reverse)
                    else:
                        movies_list.sort(key=lambda x: x.get('popularity', 0), reverse=reverse)
    except Exception as e:
        print(f"Error fetching movies: {e}")
        flash('TMDB unavailable — showing sample data', 'warning')
        movies_list = SAMPLE_MOVIES

    user_ratings = {}
    if current_user.is_authenticated and hasattr(current_user, 'is_guest') and not current_user.is_guest:
        for movie in movies_list:
            rating = get_user_rating(movie.get('id'), movie.get('media_type','movie'))
            if rating:
                user_ratings[movie.get('id')] = rating

    return render_template('movies.html', movies=movies_list, current_page=page, total_pages=500, media_type=media_type, user_ratings=user_ratings, get_poster_url=get_poster_url, get_average_rating=get_average_rating, get_rating_count=get_rating_count, get_user_rating=get_user_rating, sort_field=sort_field, sort_order=sort_order)


@main_bp.route('/search')
def search():
    query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    sort_field = request.args.get('sort', 'popularity')
    sort_order = request.args.get('order', 'desc')
    results = []
    try:
        if not query:
            flash('Please enter a search query', 'info')
        elif not Config.TMDB_API_KEY:
            flash('TMDB API key is not configured', 'danger')
        else:
            resp_movies = requests.get(f"{Config.TMDB_BASE_URL}/search/movie", params={"api_key": Config.TMDB_API_KEY, "query": query, "page": page})
            movies_data = resp_movies.json().get('results', [])
            for m in movies_data:
                m['media_type'] = 'movie'
                normalize_movie(m)

            resp_tv = requests.get(f"{Config.TMDB_BASE_URL}/search/tv", params={"api_key": Config.TMDB_API_KEY, "query": query, "page": page})
            tv_data = resp_tv.json().get('results', [])
            for t in tv_data:
                if t.get('genre_ids') and 16 in t.get('genre_ids'):
                    t['media_type'] = 'cartoon'
                else:
                    t['media_type'] = 'tv'
                t['title'] = t.get('name', t.get('title'))
                normalize_movie(t)

            results = movies_data + tv_data
            # apply chosen sorting for search results
            reverse = True if sort_order == 'desc' else False
            if sort_field == 'rating':
                results.sort(key=lambda x: x.get('vote_average', 0) or 0, reverse=reverse)
            elif sort_field == 'release_date':
                def _date_key(item):
                    d = item.get('release_date') or item.get('first_air_date') or ''
                    try:
                        return datetime.strptime(d, '%Y-%m-%d') if d else datetime.min
                    except Exception:
                        return datetime.min
                results.sort(key=_date_key, reverse=reverse)
            elif sort_field == 'title':
                results.sort(key=lambda x: (x.get('title') or '').lower(), reverse=reverse)
            else:
                results.sort(key=lambda x: x.get('popularity', 0), reverse=reverse)
            results = results[:40]
    except Exception as e:
        print(f"Error during search: {e}")
        flash('TMDB unavailable — showing sample data for search', 'warning')
        # simple local search fallback
        results = [m for m in SAMPLE_MOVIES if query.lower() in m.get('title','').lower()]

    user_ratings = {}
    if current_user.is_authenticated and hasattr(current_user, 'is_guest') and not current_user.is_guest:
        for movie in results:
            rating = get_user_rating(movie['id'], movie.get('media_type','movie'))
            if rating:
                user_ratings[movie['id']] = rating

    return render_template('movies.html', movies=results, query=query, current_page=page, total_pages=500, user_ratings=user_ratings, get_poster_url=get_poster_url, get_average_rating=get_average_rating, get_rating_count=get_rating_count, get_user_rating=get_user_rating, sort_field=sort_field, sort_order=sort_order)


@main_bp.route('/movie/<int:movie_id>')
def movie_details(movie_id):
    media_type = request.args.get('type', 'movie').lower()
    try:
        if not Config.TMDB_API_KEY:
            flash('TMDB API key is not configured', 'danger')
            return redirect(url_for('main.movies'))

        if media_type not in ['movie', 'tv', 'cartoon']:
            media_type = 'movie'

        endpoint = 'tv' if media_type in ['tv', 'cartoon'] else 'movie'
        resp = requests.get(f"{Config.TMDB_BASE_URL}/{endpoint}/{movie_id}", params={"api_key": Config.TMDB_API_KEY})
        
        # Only try fallback if type parameter was not explicitly provided
        if resp.status_code == 404 and 'type' not in request.args:
            if endpoint == 'movie':
                resp = requests.get(f"{Config.TMDB_BASE_URL}/tv/{movie_id}", params={"api_key": Config.TMDB_API_KEY})
                endpoint = 'tv'
            elif endpoint == 'tv':
                resp = requests.get(f"{Config.TMDB_BASE_URL}/movie/{movie_id}", params={"api_key": Config.TMDB_API_KEY})
                endpoint = 'movie'
        
        resp.raise_for_status()
        content = resp.json()
        # normalize content dict for templates
        normalize_movie(content)
        if 'name' in content and 'title' not in content:
            content['title'] = content['name']
    except Exception as e:
        print(f"Error fetching content details: {e}")
        flash('Error loading content details', 'danger')
        return redirect(url_for('main.movies'))

    in_watchlist = False
    if current_user.is_authenticated and hasattr(current_user, 'is_guest') and not current_user.is_guest:
        in_watchlist = get_user_watchlist_status(movie_id, media_type)

    return render_template('details.html', movie=content, media_type=media_type, in_watchlist=in_watchlist, user_rating=get_user_rating(movie_id, media_type), average_rating=get_average_rating(movie_id, media_type), rating_count=get_rating_count(movie_id, media_type), get_poster_url=get_poster_url, get_backdrop_url=get_backdrop_url, get_user_rating=get_user_rating)


@main_bp.route('/watchlist')
@login_required
def watchlist():
    """Display user's watchlist"""
    watchlist_items = Watchlist.query.filter_by(user_id=current_user.id).all()
    return render_template('watchlist.html', watchlist=watchlist_items, get_poster_url=get_poster_url, get_user_rating=get_user_rating)


@main_bp.route('/watchlist/add', methods=['POST'])
@login_required
def add_to_watchlist():
    """Add movie to user's watchlist"""
    movie_id = request.form.get('movie_id', type=int)
    movie_title = request.form.get('movie_title')
    poster_path = request.form.get('poster_path')
    media_type = request.form.get('media_type', 'movie')
    
    if not movie_id or not movie_title:
        flash('Invalid movie ID or title', 'danger')
        return redirect(request.referrer or url_for('main.movies'))
    
    try:
        if not Watchlist.query.filter_by(user_id=current_user.id, movie_id=movie_id, media_type=media_type).first():
            new_watchlist_item = Watchlist(user_id=current_user.id, movie_id=movie_id, movie_title=movie_title, poster_path=poster_path, media_type=media_type)
            db.session.add(new_watchlist_item)
            db.session.commit()
            flash('Added to watchlist', 'success')
        else:
            flash('Already in watchlist', 'info')
    except IntegrityError:
        # Handle existing row when DB unique constraint prevents insert (possible older rows without media_type)
        db.session.rollback()
        flash('Already in watchlist', 'info')
    return redirect(request.referrer or url_for('main.movies'))


@main_bp.route('/watchlist/remove', methods=['POST'])
@login_required
def remove_from_watchlist():
    """Remove movie from user's watchlist"""
    movie_id = request.form.get('movie_id', type=int)
    media_type = request.form.get('media_type', 'movie')
    if not movie_id:
        flash('Invalid movie ID', 'danger')
        return redirect(request.referrer or url_for('main.watchlist'))
    
    watchlist_item = Watchlist.query.filter_by(user_id=current_user.id, movie_id=movie_id, media_type=media_type).first()
    if watchlist_item:
        db.session.delete(watchlist_item)
        db.session.commit()
        flash('Removed from watchlist', 'success')
    return redirect(request.referrer or url_for('main.watchlist'))


@main_bp.route('/ratings')
@login_required
def my_ratings():
    """Display user's ratings"""
    ratings = Rating.query.filter_by(user_id=current_user.id).all()
    return render_template('ratings.html', ratings=ratings, get_poster_url=get_poster_url, get_user_rating=get_user_rating)


@main_bp.route('/rate', methods=['POST'])
@login_required
def rate_movie():
    """Rate a movie"""
    movie_id = request.form.get('movie_id', type=int)
    rating_value = request.form.get('rating', type=int)
    movie_title = request.form.get('movie_title')
    poster_path = request.form.get('poster_path')
    media_type = request.form.get('media_type', 'movie')
    
    if not movie_id or not rating_value or not movie_title:
        flash('Invalid movie ID, rating, or title', 'danger')
        return redirect(request.referrer or url_for('main.movies'))
    
    if not (1 <= rating_value <= 5):
        flash('Rating must be between 1 and 5', 'danger')
        return redirect(request.referrer or url_for('main.movies'))
    
    existing_rating = Rating.query.filter_by(user_id=current_user.id, movie_id=movie_id, media_type=media_type).first()
    if existing_rating:
        existing_rating.rating = rating_value
        existing_rating.movie_title = movie_title
        existing_rating.poster_path = poster_path
        existing_rating.media_type = media_type
        existing_rating.created_at = datetime.now()
        flash('Rating updated', 'success')
    else:
        new_rating = Rating(user_id=current_user.id, movie_id=movie_id, rating=rating_value, movie_title=movie_title, poster_path=poster_path, media_type=media_type)
        db.session.add(new_rating)
        flash('Rating saved', 'success')
    
    db.session.commit()
    return redirect(request.referrer or url_for('main.movies'))


@main_bp.route('/unrate/<int:movie_id>', methods=['POST'])
@login_required
def unrate_movie(movie_id):
    """Remove rating for a movie"""
    media_type = request.form.get('media_type', 'movie')
    rating = Rating.query.filter_by(user_id=current_user.id, movie_id=movie_id, media_type=media_type).first()
    if rating:
        db.session.delete(rating)
        db.session.commit()
        flash('Rating removed', 'success')
    return redirect(request.referrer or url_for('main.my_ratings'))


@main_bp.route('/profile')
@login_required
def profile():
    """Display user's profile"""
    watchlist_count = Watchlist.query.filter_by(user_id=current_user.id).count()
    ratings_count = Rating.query.filter_by(user_id=current_user.id).count()
    
    recent_watchlist = Watchlist.query.filter_by(user_id=current_user.id).order_by(Watchlist.created_at.desc()).limit(5).all()
    recent_ratings = Rating.query.filter_by(user_id=current_user.id).order_by(Rating.created_at.desc()).limit(5).all()
    
    stats = {
        'watchlist_count': watchlist_count,
        'ratings_count': ratings_count,
        'member_since': current_user.created_at.strftime('%B %Y') if hasattr(current_user, 'created_at') else 'N/A'
    }
    
    return render_template('profile.html', user=current_user, stats=stats, recent_watchlist=recent_watchlist, recent_ratings=recent_ratings, get_poster_url=get_poster_url, get_user_rating=get_user_rating)


@main_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit user's profile.

    Verifies `current_password`, allows changing `username` and optionally `new_password`.
    Matches the form fields in `templates/edit_profile.html`.
    """
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Require current password for any change
        if not current_password or not current_user.check_password(current_password):
            flash('Current password is required and must be correct', 'danger')
            return redirect(url_for('main.edit_profile'))

        # Update username if provided and different
        if username and username != current_user.username:
            # ensure not empty
            current_user.username = username

        # Handle password change if requested
        if new_password:
            if new_password != confirm_password:
                flash('New password and confirmation do not match', 'danger')
                return redirect(url_for('main.edit_profile'))
            if len(new_password) < 6:
                flash('New password must be at least 6 characters', 'danger')
                return redirect(url_for('main.edit_profile'))
            current_user.set_password(new_password)

        try:
            db.session.commit()
            flash('Profile updated successfully', 'success')
            return redirect(url_for('main.profile'))
        except Exception:
            db.session.rollback()
            flash('Error updating profile', 'danger')
            return redirect(url_for('main.edit_profile'))

    return render_template('edit_profile.html', user=current_user)


@main_bp.route('/profile/delete', methods=['POST'])
@login_required
def delete_account():
    """Delete user account"""
    user_id = current_user.id
    try:
        Watchlist.query.filter_by(user_id=user_id).delete()
        Rating.query.filter_by(user_id=user_id).delete()
        User.query.filter_by(id=user_id).delete()
        db.session.commit()
        flash('Account deleted successfully', 'success')
        return redirect(url_for('main.index'))
    except Exception as e:
        db.session.rollback()
        flash('Error deleting account', 'danger')
        return redirect(url_for('main.profile'))


# ============================================================================
# ADMIN PANEL ROUTES - Database management and user control
# ============================================================================
# These routes are restricted to admin users only and provide interface for
# managing the database, users, and application settings

def admin_required(f):
    """Decorator to check if current user is an admin"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not hasattr(current_user, 'is_admin') or not current_user.is_admin:
            flash('Admin access required', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


@main_bp.route('/admin')
@login_required
@admin_required
def admin_panel():
    """Admin console - displays users and system statistics"""
    all_users = User.query.all()
    
    # Calculate statistics
    total_users = len(all_users)
    regular_users = sum(1 for u in all_users if not u.is_guest and not u.is_admin)
    admin_users = sum(1 for u in all_users if u.is_admin)
    guest_users = sum(1 for u in all_users if u.is_guest)
    
    # Database statistics
    total_watchlist_items = Watchlist.query.count()
    total_ratings = Rating.query.count()
    
    stats = {
        'total_users': total_users,
        'regular_users': regular_users,
        'admin_users': admin_users,
        'guest_users': guest_users,
        'total_watchlist_items': total_watchlist_items,
        'total_ratings': total_ratings
    }
    
    return render_template('admin.html', users=all_users, stats=stats)


@main_bp.route('/admin/user/<int:user_id>/toggle-admin', methods=['POST'])
@login_required
@admin_required
def toggle_admin_status(user_id):
    """Toggle admin status for a user"""
    user = User.query.get(user_id)
    
    if not user:
        flash('User not found', 'danger')
        return redirect(url_for('main.admin_panel'))
    
    # Prevent removing admin status from yourself
    if user_id == current_user.id:
        flash('Cannot remove your own admin status', 'warning')
        return redirect(url_for('main.admin_panel'))
    
    try:
        user.is_admin = not user.is_admin
        db.session.commit()
        status = 'Admin privileges granted' if user.is_admin else 'Admin privileges removed'
        flash(f'{user.username}: {status}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating user: {str(e)}', 'danger')
    
    return redirect(url_for('main.admin_panel'))


@main_bp.route('/admin/user/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_user(user_id):
    """Admin function to delete a user and all their data"""
    user = User.query.get(user_id)
    
    if not user:
        flash('User not found', 'danger')
        return redirect(url_for('main.admin_panel'))
    
    # Prevent deleting yourself
    if user_id == current_user.id:
        flash('Cannot delete your own account from admin panel', 'warning')
        return redirect(url_for('main.admin_panel'))
    
    try:
        username = user.username
        # Delete all user's data
        Watchlist.query.filter_by(user_id=user_id).delete()
        Rating.query.filter_by(user_id=user_id).delete()
        User.query.filter_by(id=user_id).delete()
        db.session.commit()
        flash(f'User "{username}" deleted successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting user: {str(e)}', 'danger')
    
    return redirect(url_for('main.admin_panel'))


@main_bp.route('/admin/user/<int:user_id>/reset-password', methods=['POST'])
@login_required
@admin_required
def admin_reset_password(user_id):
    """Admin function to reset a user's password"""
    user = User.query.get(user_id)
    
    if not user:
        flash('User not found', 'danger')
        return redirect(url_for('main.admin_panel'))
    
    # Prevent resetting your own password this way
    if user_id == current_user.id:
        flash('Use profile settings to change your own password', 'warning')
        return redirect(url_for('main.admin_panel'))
    
    try:
        new_password = request.form.get('new_password', 'password123')
        user.set_password(new_password)
        db.session.commit()
        flash(f'Password for "{user.username}" reset to: {new_password}', 'warning')
    except Exception as e:
        db.session.rollback()
        flash(f'Error resetting password: {str(e)}', 'danger')
    
    return redirect(url_for('main.admin_panel'))


@main_bp.route('/admin/user/create', methods=['POST'])
@login_required
@admin_required
def admin_create_user():
    """Admin function to create a new user"""
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()
    is_admin_flag = True if request.form.get('is_admin') == 'on' else False

    errors = []
    if not username or len(username) < 3:
        errors.append('Username must be at least 3 characters')
    if not email or '@' not in email:
        errors.append('Valid email is required')
    if password and len(password) < 6:
        errors.append('Password must be at least 6 characters')
    if User.query.filter_by(username=username).first():
        errors.append('Username already exists')
    if User.query.filter_by(email=email).first():
        errors.append('Email already exists')

    if errors:
        for e in errors:
            flash(e, 'danger')
        return redirect(url_for('main.admin_panel'))

    try:
        new_user = User(username=username, email=email)
        # If no password provided, use a generated default
        if password:
            new_user.set_password(password)
        else:
            new_user.set_password('changeme123')
        new_user.is_admin = is_admin_flag
        db.session.add(new_user)
        db.session.commit()
        flash(f'User "{username}" created successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error creating user: {str(e)}', 'danger')

    return redirect(url_for('main.admin_panel'))


@main_bp.route('/admin/database/clear-ratings', methods=['POST'])
@login_required
@admin_required
def admin_clear_ratings():
    """Admin function to clear all ratings from database"""
    try:
        count = Rating.query.count()
        Rating.query.delete()
        db.session.commit()
        flash(f'Cleared {count} ratings from database', 'warning')
    except Exception as e:
        db.session.rollback()
        flash(f'Error clearing ratings: {str(e)}', 'danger')
    
    return redirect(url_for('main.admin_panel'))


@main_bp.route('/admin/database/clear-watchlist', methods=['POST'])
@login_required
@admin_required
def admin_clear_watchlist():
    """Admin function to clear all watchlist items from database"""
    try:
        count = Watchlist.query.count()
        Watchlist.query.delete()
        db.session.commit()
        flash(f'Cleared {count} watchlist items from database', 'warning')
    except Exception as e:
        db.session.rollback()
        flash(f'Error clearing watchlist: {str(e)}', 'danger')
    
    return redirect(url_for('main.admin_panel'))


@main_bp.route('/admin/database/export', methods=['GET'])
@login_required
@admin_required
def admin_export_data():
    """Admin function to export database to JSON"""
    import json
    from flask import make_response
    
    try:
        users_data = []
        for user in User.query.all():
            users_data.append({
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'is_admin': user.is_admin,
                'is_guest': user.is_guest,
                'created_at': user.created_at.isoformat() if user.created_at else None,
                'last_login': user.last_login.isoformat() if user.last_login else None
            })
        
        ratings_data = []
        for rating in Rating.query.all():
            ratings_data.append({
                'id': rating.id,
                'user_id': rating.user_id,
                'movie_id': rating.movie_id,
                'movie_title': rating.movie_title,
                'rating': rating.rating,
                'created_at': rating.created_at.isoformat() if rating.created_at else None
            })
        
        watchlist_data = []
        for item in Watchlist.query.all():
            watchlist_data.append({
                'id': item.id,
                'user_id': item.user_id,
                'movie_id': item.movie_id,
                'movie_title': item.movie_title,
                'media_type': item.media_type if hasattr(item, 'media_type') else 'movie',
                'created_at': item.created_at.isoformat() if item.created_at else None
            })
        
        export_data = {
            'users': users_data,
            'ratings': ratings_data,
            'watchlist': watchlist_data,
            'export_date': datetime.utcnow().isoformat()
        }
        
        response = make_response(json.dumps(export_data, indent=2))
        response.headers['Content-Disposition'] = 'attachment; filename=database_export.json'
        response.headers['Content-Type'] = 'application/json'
        return response
    except Exception as e:
        flash(f'Error exporting data: {str(e)}', 'danger')
        return redirect(url_for('main.admin_panel'))
