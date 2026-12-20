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


def authenticate(username, password):
    """Return (user, seconds to wait), with no user for an incorrect or throttled login."""
    username_key = normalize_username(username)
    try:
        name_bytes = username_key.encode()
    except UnicodeEncodeError:
        return None, 0
    secret = current_app.secret_key.encode()
    name_bucket = digest(secret, b'login-name\0' + name_bytes, 'sha256').hex()
    ip_bucket = digest(secret, b'login-ip\0' + _client_ip(), 'sha256').hex()
    limits = {name_bucket: USERNAME_THRESHOLD, ip_bucket: IP_THRESHOLD}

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
    return db.session.get(User, user_id), 0


def _finish_attempt(limits, name_bucket, username_key, credentials):
    # Check again under the write lock so simultaneous attempts across workers
    # cannot lose increments or create a session during a newly started wait.
    # Do the expensive password check outside this transaction.
    table = LoginThrottle.__table__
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
            if name_bucket in buckets:
                connection.execute(table.delete().where(table.c.key == name_bucket))
            return credentials.id, 0

        connection.execute(table.delete().where(table.c.expires_at <= now))
        for key, threshold in limits.items():
            failures = min(buckets[key].failures + 1, threshold + len(DELAYS) - 1) if key in buckets else 1
            delay = DELAYS[failures - threshold] if failures >= threshold else 0
            values = {'failures': failures, 'blocked_until': now + delay, 'expires_at': now + FAILURE_TTL}
            connection.execute(insert(table).values(key=key, **values).on_conflict_do_update(
                index_elements=[table.c.key], set_=values,
            ))
            wait = max(wait, delay)
    return None, wait


def login_wait_message(seconds):
    duration = '1 Sekunde' if seconds == 1 else f'{seconds} Sekunden'
    return f'Zu viele fehlgeschlagene Anmeldeversuche. Bitte warte {duration} und versuche es erneut.'
