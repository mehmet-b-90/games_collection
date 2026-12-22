"""JSON session API for native clients; shares Flask-Login and CSRF with the web UI."""
from flask import Blueprint, current_app, jsonify, request, session
from flask_login import current_user, logout_user, login_required
from flask_wtf.csrf import generate_csrf
from ..avatars import avatar_for, avatar_presets
from ..igdb import get_igdb_credentials
from ..database import api_error
from ..game_defaults import get_defaults
from ..imprint import imprint_enabled
from ..login_throttle import authenticate, login_wait_message
from ..playstation import import_blocker
from ..privacy import privacy_enabled
from ..two_factor import (LOGIN_EXPIRED, cancel_login_challenge, establish_session, finish_login_challenge,
                          start_login_challenge)

session_bp = Blueprint('session', __name__, url_prefix='/api')


def session_response():
    user = None
    if current_user.is_authenticated:
        user = {**current_user.to_dict(), **avatar_for(current_user.id), 'ui_theme': current_user.ui_theme,
                'game_defaults': get_defaults(current_user.id)}
    playstation_blocker = import_blocker()
    playstation = playstation_blocker is None
    response = jsonify({
        'api_version': 1,
        'capabilities': {'idempotent_game_writes': True, 'friendships': True, 'custom_covers': True,
                         'game_defaults': True, 'game_copies': True, 'wishlist': True, 'game_playtime': True,
                         'steam_import': bool(current_app.config['STEAM_WEB_API_KEY']),
                         'playstation_import': playstation, 'playstation_trophy_refresh': playstation,
                         'game_addons': True, 'game_copy_addons': True,
                         'profile_avatars': True, 'admin_control_panel': True, 'totp': True},
        'privacy_enabled': privacy_enabled(),
        'imprint_enabled': imprint_enabled(),
        'authenticated': user is not None,
        'user': user,
        'playstation_import_blocker': playstation_blocker,
        'avatar_presets': avatar_presets() if user is not None else [],
        'csrf_token': generate_csrf(),
    })
    response.headers['Cache-Control'] = 'no-store'
    return response


@session_bp.route('/session', methods=['GET', 'POST', 'DELETE'])
def manage_session():
    if request.method == 'GET':
        # An anonymous client also needs a CSRF token before submitting its login.
        return session_response()
    if request.method == 'DELETE':
        cancel_login_challenge()
        session.clear()
        logout_user()
        return session_response()
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) - {'username', 'password', 'remember'}:
        return api_error('Es werden Benutzername, Passwort und optional remember erwartet.')
    username, password = data.get('username'), data.get('password')
    remember = data.get('remember', False)
    if not isinstance(username, str) or not isinstance(password, str) or not isinstance(remember, bool):
        return api_error('Ungültige Anmeldedaten.')
    if not 1 <= len(username.strip()) <= 150 or not 1 <= len(password) <= 4096:
        return api_error('Ungültige Anmeldedaten.')
    cancel_login_challenge()
    user, wait = authenticate(username, password)
    if wait:
        response, status = api_error(login_wait_message(wait), 429)
        return response, status, {'Retry-After': str(wait)}
    if user is None:
        return api_error('Falscher Benutzername oder Passwort.', 401)
    if user.security and user.security.secret:
        start_login_challenge(user, remember)
        return {'code': 'totp_required', 'csrf_token': generate_csrf(),
                'error': 'Ein Authenticator-Code ist erforderlich. Falls keine Codeabfrage erscheint, aktualisiere die App.'}, 403
    establish_session(user, remember)
    return session_response()


@session_bp.post('/session/totp')
def login_totp():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != {'code'} or not isinstance(data['code'], str) or not 1 <= len(data['code']) <= 64:
        return api_error('Gib einen Authenticator- oder Wiederherstellungscode ein.')
    code = data['code'].strip()
    user, identity, wait, error = finish_login_challenge(code)
    if wait:
        response, status = api_error(login_wait_message(wait), 429)
        return response, status, {'Retry-After': str(wait)}
    if error:
        return api_error(error, 410 if error == LOGIN_EXPIRED else 403)
    establish_session(user, session.get('totp_remember', False), identity, used_recovery=len(code) > 6)
    return session_response()


@session_bp.delete('/session/totp')
def cancel_totp():
    cancel_login_challenge()
    return session_response()


@session_bp.route('/igdb-token', methods=['POST'])
@login_required
def igdb_token():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or data:
        return api_error('Es wird ein leeres JSON-Objekt erwartet.')
    credentials = get_igdb_credentials(verify=True)
    if credentials is None:
        return api_error('IGDB-Zugang nicht verfügbar. Prüfe die Twitch-Konfiguration des Servers.', 503)
    response = jsonify(credentials)
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Pragma'] = 'no-cache'
    return response
