from models.registry import User


def get_user_by_id(user_id):
    return User.query.get(user_id)


def find_by_identifier(identifier):
    return User.query.filter((User.email == identifier) | (User.username == identifier)).first()


def create_user(username, email, password):
    user = User(username=username, email=email)
    user.set_password(password)
    return user


def delete_user(user):
    from models import db
    db.session.delete(user)
    db.session.commit()
