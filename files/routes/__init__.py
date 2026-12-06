from .admin import admin_bp
from .friends import friends_bp
from .auth import auth_bp
from .games import games_bp
from .main import main_bp
from .users import users_bp
from .session import session_bp
from .wishlist import wishlist_bp
from .steam import steam_bp
from .playstation import playstation_bp

def register_blueprints(app):
    for blueprint in (auth_bp, main_bp, games_bp, users_bp, session_bp, friends_bp, admin_bp, wishlist_bp, steam_bp, playstation_bp):
        app.register_blueprint(blueprint)
