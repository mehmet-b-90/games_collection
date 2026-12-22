"""Shared password verification and throttling for the web and native logins."""
from hmac import digest
from ipaddress import IPv6Address, ip_address
from math import ceil
from time import time

from flask import current_app, request
from sqlalchemy.dialects.sqlite import insert
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db
from .models import LoginThrottle, User
from .validation import normalize_username

USERNAME_THRESHOLD = 5
IP_THRESHOLD = 12
FAILURE_TTL = 300
DELAYS = (5, 10, 20, 30)
# Give unknown names the same password-check cost as newly created accounts.
DUMMY_PASSWORD_HASH = generate_password_hash('unused-login-password')


def _parse_ip(value):
    try:
        address = ip_address(value)
    except ValueError:
        return None
    if isinstance(address, IPv6Address) and address.ipv4_mapped is not None:
        return address.ipv4_mapped
    return address


def _client_ip():
    peer = _parse_ip(request.remote_addr or '')
    if peer is None:
        return b''
    trusted_proxies = current_app.config['LOGIN_TRUSTED_PROXIES']
    address = peer
    for forwarded in reversed(request.headers.get('X-Forwarded-For', '').split(',')):
        if not any(address in network for network in trusted_proxies):
            break
        address = _parse_ip(forwarded.strip())
        if address is None:
            return peer.packed
    return address.packed


def _active_buckets(connection, keys, now):
    table = LoginThrottle.__table__
    rows = connection.execute(table.select().where(table.c.key.in_(keys), table.c.expires_at > now))
    return {row.key: row for row in rows}


def _remaining_wait(buckets, now):
    return max((ceil(row.blocked_until - now) for row in buckets.values() if row.blocked_until > now), default=0)


def _limits(scope, identity):
    secret = current_app.secret_key.encode()
    name = digest(secret, scope + b'-name\0' + identity, 'sha256').hex()
    ip = digest(secret, scope + b'-ip\0' + _client_ip(), 'sha256').hex()
    return name, {name: USERNAME_THRESHOLD, ip: IP_THRESHOLD}


def _record_result(connection, name_bucket, limits, buckets, now, success):
    table = LoginThrottle.__table__
    if success:
        if name_bucket in buckets:
            connection.execute(table.delete().where(table.c.key == name_bucket))
        return 0
    wait = 0
    connection.execute(table.delete().where(table.c.expires_at <= now))
    for key, threshold in limits.items():
        failures = min(buckets[key].failures + 1, threshold + len(DELAYS) - 1) if key in buckets else 1
        delay = DELAYS[failures - threshold] if failures >= threshold else 0
        values = {'failures': failures, 'blocked_until': now + delay, 'expires_at': now + FAILURE_TTL}
        connection.execute(insert(table).values(key=key, **values).on_conflict_do_update(
            index_elements=[table.c.key], set_=values,
        ))
        wait = max(wait, delay)
    return wait


def check_factor(user_id, verify):
    """Check and consume a code within the caller's SQLite write transaction."""
    connection = db.session.connection()
    now = time()
    name, limits = _limits(b'totp', str(user_id).encode())
    buckets = _active_buckets(connection, limits.keys(), now)
    wait = _remaining_wait(buckets, now)
    if wait:
        return False, wait
    success = verify()
    return success, _record_result(connection, name, limits, buckets, now, success)


def authenticate(username, password):
    """Return (user, seconds to wait), with no user for an incorrect or throttled login."""
    username_key = normalize_username(username)
    try:
        name_bytes = username_key.encode()
    except UnicodeEncodeError:
        return None, 0
    name_bucket, limits = _limits(b'login', name_bytes)

    with db.engine.connect() as connection:
        now = time()
        wait = _remaining_wait(_active_buckets(connection, limits.keys(), now), now)
        if wait:
            return None, wait
        credentials = connection.execute(db.select(User.id, User.password).filter_by(username_key=username_key)).first()

    try:
        password_matches = check_password_hash(credentials.password if credentials else DUMMY_PASSWORD_HASH, password)
    except UnicodeEncodeError:
        password_matches = False
    user_id, wait = _finish_attempt(limits, name_bucket, username_key, credentials if password_matches else None)
    if user_id is None:
        return None, wait
    user = db.session.get(User, user_id)
    return (user, 0) if user and user.password == credentials.password and user.username_key == username_key else (None, 0)


def _finish_attempt(limits, name_bucket, username_key, credentials):
    # Check again under the write lock so simultaneous attempts across workers
    # cannot lose increments or create a session during a newly started wait.
    # Do the expensive password check outside this transaction.
    with db.engine.begin() as connection:
        connection.exec_driver_sql('BEGIN IMMEDIATE')
        now = time()
        buckets = _active_buckets(connection, limits.keys(), now)
        wait = _remaining_wait(buckets, now)
        if wait:
            return None, wait
        if credentials and connection.scalar(db.select(User.id).filter_by(
            id=credentials.id, username_key=username_key, password=credentials.password,
        )) is not None:
            _record_result(connection, name_bucket, limits, buckets, now, True)
            return credentials.id, 0
        return None, _record_result(connection, name_bucket, limits, buckets, now, False)


def login_wait_message(seconds):
    duration = '1 Sekunde' if seconds == 1 else f'{seconds} Sekunden'
    return f'Zu viele fehlgeschlagene Anmeldeversuche. Bitte warte {duration} und versuche es erneut.'
