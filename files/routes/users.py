from flask import Blueprint, request, jsonify
from flask_login import current_user, login_required, logout_user
from sqlalchemy import func
from werkzeug.security import check_password_hash, generate_password_hash
from ..database import api_error, commit_changes
from ..extensions import db
from ..models import Game, User
from ..validation import normalize_username

users_bp = Blueprint('users', __name__, url_prefix='/api')
UI_THEMES = {'cinematic', 'editorial'}

def json_object():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None

@users_bp.route('/users', methods=['GET'])
@login_required
def get_users():
    if not current_user.is_admin:
        return api_error('Du hast keine Berechtigung für diese Aktion.', 403)
    statement = (
        db.select(User.id, User.username, User.is_admin, func.count(Game.id).label('games'))
        .outerjoin(Game, Game.user_id == User.id)
        .where(User.is_admin.is_(False))
        .group_by(User.id, User.username, User.is_admin)
        .order_by(User.username_key, User.id)
    )
    return [dict(row) for row in db.session.execute(statement).mappings()]

@users_bp.route('/users/<int:user_id>', methods=['PUT', 'DELETE'])
@login_required
def manage_user(user_id):
    if not current_user.is_admin:
        return api_error('Du hast keine Berechtigung für diese Aktion.', 403)
    if user_id > 2**63 - 1:
        return api_error('Das Konto wurde nicht gefunden.', 404)
    user = db.get_or_404(User, user_id)
    if user.is_admin:
        return api_error('Admin-Konten können ihre Zugangsdaten in den eigenen Kontoeinstellungen ändern.', 403)
    if request.method == 'DELETE':
        db.session.delete(user)
        return commit_changes() or {'status': 'deleted'}
    data = json_object()
    if data is None:
        return api_error('Es wird ein JSON-Objekt erwartet.')
    unexpected = set(data) - {'username', 'password'}
    if unexpected:
        return api_error(f'Unbekannte Felder: {", ".join(sorted(unexpected))}.')
    if 'username' in data:
        username = data['username'].strip() if isinstance(data['username'], str) else ''
        if not 3 <= len(username) <= 150:
            return api_error('Der Benutzername muss 3 bis 150 Zeichen lang sein.')
        if User.query.filter(User.username_key == normalize_username(username), User.id != user_id).first():
            return api_error('Benutzername existiert bereits')
        user.username = username
        user.username_key = normalize_username(username)
    if data.get('password') != '' and 'password' in data:
        if not isinstance(data['password'], str) or not 8 <= len(data['password']) <= 4096:
            return api_error('Das Passwort muss 8 bis 4096 Zeichen lang sein.')
        user.password = generate_password_hash(data['password'])
    return commit_changes('Benutzername existiert bereits.') or {'status': 'updated'}

@users_bp.route('/account', methods=['PUT', 'DELETE'])
@login_required
def manage_account():
    data = json_object()
    if data is None:
        return api_error('Es wird ein JSON-Objekt erwartet.')
    unexpected = set(data) - {'username', 'current_password', 'new_password', 'new_password_confirm'}
    if unexpected:
        return api_error(f'Unbekannte Felder: {", ".join(sorted(unexpected))}.')
    current_password = data.get('current_password')
    password_hash = current_user.password
    if not isinstance(current_password, str) or not check_password_hash(password_hash, current_password):
        return api_error('Das aktuelle Passwort ist nicht korrekt.', 403)
    user = current_user._get_current_object()
    if request.method == 'DELETE':
        # Test for another admin inside the delete statement so concurrent
        # self-deletions cannot both remove the last administrator.
        other = User.__table__.alias('other_user')
        another_admin = db.select(other.c.id).where(other.c.id != user.id, other.c.is_admin.is_(True)).exists()
        removed = db.session.execute(db.delete(User).where(
            User.id == user.id, User.is_admin.is_(False) | another_admin,
        ))
        if not removed.rowcount:
            db.session.rollback()
            return api_error('Das letzte Admin-Konto kann nicht gelöscht werden.', 409)
        error = commit_changes()
        if error:
            return error
        logout_user()
        return {'status': 'deleted'}
    new_password = data.get('new_password', '')
    confirmation = data.get('new_password_confirm', '')
    if not isinstance(new_password, str) or not isinstance(confirmation, str):
        return api_error('Die Passwortfelder müssen Text enthalten.')
    if new_password and not 8 <= len(new_password) <= 4096:
        return api_error('Das neue Passwort muss 8 bis 4096 Zeichen lang sein.')
    if new_password and new_password != confirmation:
        return api_error('Die neuen Passwörter stimmen nicht überein.')
    update_username = 'username' in data or not new_password
    if update_username:
        username = data.get('username')
        if not isinstance(username, str):
            return api_error('Der Benutzername ist erforderlich.')
        username = username.strip()
        if not 3 <= len(username) <= 150:
            return api_error('Der Benutzername muss 3 bis 150 Zeichen lang sein.')
        username_key = normalize_username(username)
        if User.query.filter(User.username_key == username_key, User.id != user.id).first():
            return api_error('Benutzername existiert bereits.')
    if new_password:
        # A concurrent reset must not be overwritten using the previous password.
        changed = db.session.execute(db.update(User).where(User.id == user.id, User.password == password_hash)
                                     .values(password=generate_password_hash(new_password)))
        if not changed.rowcount:
            db.session.rollback()
            return api_error('Das Passwort wurde zwischenzeitlich geändert. Gib das aktuelle Passwort ein.', 409)
    if update_username:
        user.username = username
        user.username_key = username_key
    error = commit_changes('Benutzername existiert bereits.')
    return error or {'status': 'updated', 'username': user.username}


@users_bp.route('/account/theme', methods=['PUT'])
@login_required
def update_theme():
    data = json_object()
    if data is None or set(data) != {'theme'}:
        return api_error('Es wird ausschließlich das Feld "theme" erwartet.')
    theme = data['theme']
    if not isinstance(theme, str) or theme not in UI_THEMES:
        return api_error('Unbekannter Darstellungsmodus.')
    current_user.ui_theme = theme
    error = commit_changes()
    return error or {'status': 'updated', 'theme': theme}


@users_bp.route('/account/game-defaults', methods=['GET', 'PUT'])
@login_required
def game_defaults():
    from ..game_defaults import get_defaults, validate_defaults
    from ..models import UserGameDefaults
    if request.method == 'PUT':
        try:
            values = validate_defaults(request.get_json(silent=True))
        except ValueError as error:
            return api_error(str(error))
        record = db.session.get(UserGameDefaults, current_user.id)
        if record is None:
            record = UserGameDefaults(user_id=current_user.id, values=values)
            db.session.add(record)
        else:
            record.values = values
        error = commit_changes()
        if error:
            return error
    response = jsonify(get_defaults(current_user.id))
    response.headers['Cache-Control'] = 'no-store'
    return response
