from flask import render_template, request
from flask_login import current_user
from ..database import api_error
from .admin import admin_bp
from .avatars import avatars_bp
from .friends import friends_bp
from .auth import auth_bp
from .games import games_bp
from .main import main_bp
from .users import users_bp
from .session import session_bp
from .security import security_bp
from .wishlist import wishlist_bp
from .steam import steam_bp
from .playstation import playstation_bp

def register_blueprints(app):
    for blueprint in (auth_bp, main_bp, games_bp, users_bp, session_bp, friends_bp, admin_bp,
                      wishlist_bp, steam_bp, playstation_bp, avatars_bp, security_bp):
        app.register_blueprint(blueprint)

    @app.before_request
    def restrict_collection_to_players():
        if request.blueprint not in {'games', 'friends', 'wishlist', 'steam', 'playstation'} and request.endpoint not in {
            'users.game_defaults', 'session.igdb_token',
        }:
            return
        if current_user.is_authenticated and current_user.is_admin:
            message = 'Für diese Funktion benötigst du ein reguläres Benutzerkonto.'
            if request.path.startswith('/api/'):
                return api_error(message, 403)
            return render_template('error.html', message=message), 403
