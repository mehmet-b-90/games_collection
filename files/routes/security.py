from flask import Blueprint, request
from flask_login import current_user, login_required
from flask_wtf.csrf import generate_csrf

from ..database import api_error
from ..extensions import db
from ..login_throttle import check_factor, login_wait_message
from ..two_factor import (INVALID_CODE, begin_setup, confirm_setup, own_security_transaction, password_matches, recent_recovery,
                          replace_recovery_codes, rotate_sessions, valid_setup, verify_existing)

security_bp = Blueprint('security', __name__, url_prefix='/api/account/security')
FIELDS = {
    'start': {'password'}, 'confirm': {'setup_id', 'code'}, 'cancel': {'setup_id'},
    'disable': {'password', 'code'}, 'recover': {'password', 'code'},
}


@security_bp.get('')
@login_required
def status():
    record = current_user.security
    return {'enabled': bool(record and record.secret), 'recent_recovery': recent_recovery()}


@security_bp.post('/totp')
@login_required
def manage_totp():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get('action'), str):
        return api_error('Ungültige Sicherheitsanfrage.')
    action = data['action']
    if action not in FIELDS or set(data) != FIELDS[action] | {'action'} or any(
        not isinstance(data[field], str) or len(data[field]) > (4096 if field == 'password' else 64)
        or (not data[field] and (action, field) != ('disable', 'code'))
        for field in FIELDS[action]
    ):
        return api_error('Ungültige Sicherheitsanfrage.')

    user = current_user._get_current_object()
    # Do the expensive password check before taking the write lock. Confirm the
    # hash again in the transaction so a concurrent reset invalidates this result.
    previous_password = user.password
    verified = 'password' in data and password_matches(user, data['password'])
    record = own_security_transaction(user)
    enabled = bool(record and record.secret)

    if action in {'start', 'confirm', 'cancel'} and enabled:
        return api_error('Die Zwei-Faktor-Anmeldung ist bereits aktiv.', 409)
    if action in {'disable', 'recover'} and not enabled:
        return api_error('Die Zwei-Faktor-Anmeldung ist nicht aktiv.', 409)
    if action == 'confirm' and not valid_setup(record, user, data['setup_id']):
        return api_error('Die Einrichtung ist abgelaufen. Starte sie bitte erneut.', 409)

    if action == 'start':
        accepted, wait = check_factor(user.id, lambda: verified and user.password == previous_password)
        if accepted:
            return begin_setup(record, user)
    elif action == 'cancel':
        if valid_setup(record, user, data['setup_id']):
            record.pending = None
        db.session.commit()
        return {'enabled': False}
    elif action == 'confirm':
        accepted, wait = check_factor(user.id, lambda: confirm_setup(record, data['code'].strip()))
        if accepted:
            codes = replace_recovery_codes(record)
            rotate_sessions(record, user)
            return {'enabled': True, 'recovery_codes': codes, 'csrf_token': generate_csrf()}
    else:
        code = data['code'].strip()
        accepted, wait = check_factor(user.id, lambda: verified and user.password == previous_password and (
            verify_existing(record, code) if code else action == 'disable' and recent_recovery()
        ))
        if accepted:
            if action == 'recover':
                codes = replace_recovery_codes(record)
                db.session.commit()
                return {'enabled': True, 'recovery_codes': codes}
            record.secret = record.last_step = record.pending = None
            record.recovery_hashes = []
            rotate_sessions(record, user)
            return {'enabled': False, 'csrf_token': generate_csrf()}

    db.session.commit()
    if wait:
        response, status_code = api_error(login_wait_message(wait), 429)
        return response, status_code, {'Retry-After': str(wait)}
    message = INVALID_CODE if action == 'confirm' else 'Das Passwort oder der Code ist ungültig.'
    return api_error(message, 403)
