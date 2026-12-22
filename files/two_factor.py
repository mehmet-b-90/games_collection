"""Account TOTP, recovery codes and short-lived second-factor challenges."""
from base64 import b32encode, b64encode, urlsafe_b64encode
from hashlib import sha256
from hmac import compare_digest, digest
from io import BytesIO
from re import fullmatch
from secrets import token_bytes, token_hex, token_urlsafe
from time import time

import pyotp
import qrcode
from cryptography.fernet import Fernet, InvalidToken
from flask import abort, current_app, request, session
from flask_login import login_user, logout_user
from flask_login.config import COOKIE_NAME
from flask_login.utils import decode_cookie
from werkzeug.security import check_password_hash

from .extensions import db
from .login_throttle import check_factor
from .models import AccountSecurity, TotpChallenge, User

LOGIN_EXPIRED = 'Die Anmeldung ist abgelaufen. Gib dein Passwort erneut ein.'
INVALID_CODE = 'Der Code ist ungültig oder wurde bereits verwendet.'
LOGIN_TTL = 300
SETUP_TTL = 600


def _key(purpose):
    return digest(current_app.secret_key.encode(), purpose, 'sha256')


def _cipher():
    return Fernet(urlsafe_b64encode(_key(b'games-collection-totp-encryption-v1')))


def _decrypt(value):
    try:
        return _cipher().decrypt(value).decode('ascii')
    except InvalidToken:
        abort(503)


def _password_tag(user):
    return digest(_key(b'games-collection-totp-password-v1'), user.password.encode(), 'sha256').hex()


def password_matches(user, password):
    if not isinstance(password, str) or not 1 <= len(password) <= 4096:
        return False
    try:
        return check_password_hash(user.password, password)
    except UnicodeEncodeError:
        return False


def _matching_step(secret, code, last_step):
    if not fullmatch(r'[0-9]{6}', code):
        return None
    otp = pyotp.TOTP(secret)
    step = int(time()) // otp.interval
    for candidate in (step, step - 1, step + 1):
        if candidate >= 0 and (last_step is None or candidate > last_step) and compare_digest(otp.generate_otp(candidate), code):
            return candidate
    return None


def _recovery_code():
    text = b32encode(token_bytes(16)).decode('ascii').rstrip('=')
    return '-'.join(text[index:index + 5] for index in range(0, len(text), 5))


def _recovery_hash(code):
    return sha256(code.upper().replace('-', '').encode('ascii')).hexdigest()


def replace_recovery_codes(record):
    codes = [_recovery_code() for _ in range(10)]
    record.recovery_hashes = [_recovery_hash(code) for code in codes]
    return codes


def _consume_code(record, code):
    if fullmatch(r'[A-Za-z2-7-]{26,31}', code) and len(code.replace('-', '')) == 26:
        hashed = _recovery_hash(code)
        for previous in record.recovery_hashes:
            if compare_digest(previous, hashed):
                record.recovery_hashes = [item for item in record.recovery_hashes if item != previous]
                return True
        return False
    step = _matching_step(_decrypt(record.secret), code, record.last_step)
    if step is None:
        return False
    record.last_step = step
    return True


def provisioning(secret, username):
    uri = pyotp.TOTP(secret).provisioning_uri(name=f'{username} @ {request.host}', issuer_name='Games Collection')
    buffer = BytesIO()
    qrcode.make(uri, box_size=5).save(buffer, format='PNG')
    return {'secret': secret, 'qr_png': b64encode(buffer.getvalue()).decode('ascii')}


def establish_session(user, remember=False, identity=None, used_recovery=False):
    session.clear()
    logout_user()
    login_user(user, remember=remember)
    if identity is not None:
        session['_user_id'] = identity
    if used_recovery:
        session['totp_recovered_until'] = int(time()) + LOGIN_TTL


def recent_recovery():
    return session.get('totp_recovered_until', 0) > time()


def start_login_challenge(user, remember, steam_ticket=None):
    challenge_id = token_urlsafe(32)
    now = int(time())
    db.session.execute(db.delete(TotpChallenge).where(TotpChallenge.expires_at <= now))
    db.session.add(TotpChallenge(id=challenge_id, user_id=user.id, session_version=user.security.session_version,
                                password_tag=_password_tag(user), expires_at=now + LOGIN_TTL))
    db.session.commit()
    session.clear()
    logout_user()
    session['totp_challenge'] = challenge_id
    session['totp_remember'] = remember
    if steam_ticket:
        session['steam_browser_ticket'] = steam_ticket


def finish_login_challenge(code):
    """Return the verified user and identity, or a wait time and error."""
    challenge_id = session.get('totp_challenge')
    if not challenge_id:
        return None, None, 0, LOGIN_EXPIRED
    db.session.execute(db.text('BEGIN IMMEDIATE'))
    challenge = db.session.get(TotpChallenge, challenge_id)
    user = db.session.get(User, challenge.user_id) if challenge else None
    record = user.security if user else None
    if (challenge is None or challenge.expires_at <= time() or not record or not record.secret
            or record.session_version != challenge.session_version
            or not compare_digest(challenge.password_tag, _password_tag(user))):
        if challenge is not None:
            db.session.delete(challenge)
        db.session.commit()
        session.pop('totp_challenge', None)
        return None, None, 0, LOGIN_EXPIRED

    accepted, wait = check_factor(user.id, lambda: _consume_code(record, code))
    identity = user.get_id() if accepted else None
    if accepted:
        db.session.delete(challenge)
    db.session.commit()
    return (user, identity, 0, None) if accepted else (None, None, wait, INVALID_CODE)


def cancel_login_challenge():
    challenge_id = session.pop('totp_challenge', None)
    session.pop('totp_remember', None)
    if challenge_id:
        db.session.execute(db.delete(TotpChallenge).where(TotpChallenge.id == challenge_id))
        db.session.commit()


def own_security_transaction(user):
    """Lock the account and confirm that the requesting session is still valid."""
    identity = session.get('_user_id')
    db.session.execute(db.text('BEGIN IMMEDIATE'))
    db.session.refresh(user)
    record = db.session.get(AccountSecurity, user.id, populate_existing=True)
    version = record.session_version if record else None
    if identity != (f'{user.id}:{version}' if version else str(user.id)):
        db.session.rollback()
        abort(401)
    return record


def begin_setup(record, user):
    if record is None:
        record = AccountSecurity(user_id=user.id)
        db.session.add(record)
    secret = pyotp.random_base32()
    setup_id = token_hex(16)
    record.pending = {'id': setup_id, 'secret': _cipher().encrypt(secret.encode('ascii')).decode('ascii'),
                      'password_tag': _password_tag(user), 'expires_at': int(time()) + SETUP_TTL}
    db.session.commit()
    return {'setup_id': setup_id, **provisioning(secret, user.username)}


def valid_setup(record, user, setup_id):
    return (record and record.pending and record.pending['id'] == setup_id
            and record.pending['expires_at'] > time() and record.pending['password_tag'] == _password_tag(user))


def confirm_setup(record, code):
    step = _matching_step(_decrypt(record.pending['secret'].encode('ascii')), code, None)
    if step is None:
        return False
    record.secret = record.pending['secret'].encode('ascii')
    record.last_step = step
    record.pending = None
    return True


def verify_existing(record, code):
    return _consume_code(record, code)


def rotate_sessions(record, user):
    remember = decode_cookie(request.cookies.get(current_app.config.get('REMEMBER_COOKIE_NAME', COOKIE_NAME), '')) == user.get_id()
    record.session_version = token_hex(16)
    # Keep the new identity fixed for this response even if another security change happens next.
    new_identity = f'{user.id}:{record.session_version}'
    db.session.commit()
    establish_session(user, remember, new_identity)
