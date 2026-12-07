from time import time
from uuid import uuid4

from flask import Blueprint, flash, get_flashed_messages, redirect, render_template, request, session, url_for
from flask_login import login_required, login_user, logout_user
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.security import check_password_hash, generate_password_hash
from ..extensions import db
from ..database import log_exception, request_id
from ..models import RegistrationRequest, User
from ..registration import (MAX_PENDING_REQUESTS, REGISTRATION_MODES, REQUESTS_PER_WINDOW, REQUEST_WINDOW,
                            find_valid_invite, get_policy, mail_settings, notify_registration_request)
from ..validation import normalize_username

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    policy = get_policy()
    paths = REGISTRATION_MODES[policy.mode if policy else 'open']
    path = 'invite' if 'invite' in paths and request.args.get('weg') == 'einladung' else paths[-1]
    username = request.form.get('username', '').strip()
    invitation = request.form.get('invitation', '').strip()

    def page(error=None, status=200, notice=None):
        return render_template('auth.html', action='register', error=error, notice=notice,
                               paths=paths, registration_path=path, username=username[:150],
                               invitation=invitation if path == 'invite' and len(invitation) == 43 else ''), status

    if request.method == 'GET':
        notices = get_flashed_messages(category_filter=['registration'])
        return page(notice=notices[0] if notices else None)

    submitted_path = request.form.get('registration_path', 'open')
    if submitted_path not in paths:
        return page('Dieser Registrierungsweg ist nicht verfügbar. Verwende die angezeigte Option.', 403)
    path = submitted_path
    now = int(time())
    invalid_invite = 'Der Einladungslink ist ungültig, abgelaufen oder wurde bereits verwendet.'
    if path == 'invite' and find_valid_invite(invitation, now) is None:
        return page(invalid_invite, 403)
    password = request.form.get('password') or ''
    if not 3 <= len(username) <= 150:
        return page('Der Benutzername muss 3 bis 150 Zeichen lang sein.')
    if not 8 <= len(password) <= 4096:
        return page('Das Passwort muss 8 bis 4096 Zeichen lang sein.')
    if password != request.form.get('password_confirm'):
        return page('Die Passwörter stimmen nicht überein.')
    username_key = normalize_username(username)
    if registration_name_taken(username_key):
        return page('Benutzername existiert bereits oder wurde angefragt.')
    if path == 'approval' and approval_limit_reached(policy, now):
        return page('Derzeit werden keine weiteren Anfragen angenommen. Bitte versuche es später erneut.', 429)
    password_hash = generate_password_hash(password)
    pending_id = None
    try:
        # Recheck the mode and consume invitations under the same SQLite write lock
        # as account creation. Hashing and SMTP run outside this transaction.
        db.session.connection().exec_driver_sql('BEGIN IMMEDIATE')
        policy = get_policy()
        paths = REGISTRATION_MODES[policy.mode if policy else 'open']
        if path not in paths:
            db.session.rollback()
            path = paths[-1]
            return page('Der Registrierungsweg wurde geändert. Verwende die angezeigte Option.', 403)
        if registration_name_taken(username_key):
            db.session.rollback()
            return page('Benutzername existiert bereits oder wurde angefragt.')
        now = int(time())
        if path == 'approval':
            if approval_limit_reached(policy, now):
                db.session.rollback()
                return page('Derzeit werden keine weiteren Anfragen angenommen. Bitte versuche es später erneut.', 429)
            if policy.request_window + REQUEST_WINDOW <= now:
                policy.request_window, policy.request_count = now, 0
            policy.request_count += 1
            pending_id = uuid4().hex
            db.session.add(RegistrationRequest(id=pending_id, username=username, username_key=username_key,
                                               password=password_hash, created_at=now))
        else:
            if path == 'invite':
                invite = find_valid_invite(invitation, now)
                if invite is None:
                    db.session.rollback()
                    return page(invalid_invite, 403)
                db.session.delete(invite)
            new_user = User(username=username, username_key=username_key, password=password_hash,
                            is_admin=path == 'open' and not db.session.scalar(db.select(db.select(User.id).exists())))
            db.session.add(new_user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return page('Benutzername existiert bereits oder wurde angefragt.')
    except SQLAlchemyError:
        db.session.rollback()
        log_exception('Registrierung fehlgeschlagen')
        return page(f'Die Registrierung konnte nicht gespeichert werden. Bitte versuche es später erneut. Fehler-ID: {request_id()}', 503)
    if pending_id:
        try:
            notify_registration_request(pending_id, mail_settings())
        except SQLAlchemyError:
            db.session.rollback()
            log_exception('SMTP-Status der Registrierungsanfrage konnte nicht gespeichert werden')
        flash('Deine Anfrage wurde erfasst. Du kannst dich anmelden, sobald sie der Admin freigibt.', 'registration')
        return redirect(url_for('auth.register'), code=303)
    session.clear()
    logout_user()
    login_user(new_user)
    return redirect(url_for('main.admin_panel' if new_user.is_admin else 'main.index'))


def registration_name_taken(username_key):
    return db.session.scalar(db.select(db.or_(
        db.select(User.id).where(User.username_key == username_key).exists(),
        db.select(RegistrationRequest.id).where(RegistrationRequest.username_key == username_key).exists(),
    )))


def approval_limit_reached(policy, now):
    window_limit = policy.request_window + REQUEST_WINDOW > now and policy.request_count >= REQUESTS_PER_WINDOW
    return window_limit or RegistrationRequest.query.count() >= MAX_PENDING_REQUESTS


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password') or ''
        # Existing accounts may have passwords longer than the new write limit.
        if not 1 <= len(username) <= 150 or not password:
            return render_template('auth.html', action='login', error='Falscher Benutzername oder Passwort.')
        user = User.query.filter_by(username_key=normalize_username(username)).first()
        if user and check_password_hash(user.password, password):
            steam_browser_ticket = session.get('steam_browser_ticket')
            session.clear()
            logout_user()
            login_user(user, remember=bool(request.form.get('remember')))
            if steam_browser_ticket and not user.is_admin:
                return redirect(url_for('steam.account', ticket=steam_browser_ticket))
            return redirect(url_for('main.admin_panel' if user.is_admin else 'main.index'))
        return render_template('auth.html', action='login', error='Falscher Benutzername oder Passwort.')
    return render_template('auth.html', action='login')

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
