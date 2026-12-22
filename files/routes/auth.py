from hashlib import sha256
from time import time
from uuid import uuid4

from flask import Blueprint, abort, flash, get_flashed_messages, redirect, render_template, request, session, url_for
from flask_login import login_required, login_user, logout_user
from markupsafe import Markup
from mistune import create_markdown
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.security import generate_password_hash
from ..extensions import db
from ..database import log_exception, request_id
from ..imprint import imprint_enabled
from ..login_throttle import authenticate, login_wait_message
from ..models import AccountSecurity, Imprint, RegistrationRequest, User
from ..privacy import get_privacy_policy, privacy_enabled
from ..registration import (MAX_PENDING_REQUESTS, REGISTRATION_MODES, REQUESTS_PER_WINDOW, REQUEST_WINDOW,
                            find_valid_invite, get_policy, mail_settings, notify_registration_request)
from ..two_factor import (LOGIN_EXPIRED, cancel_login_challenge, establish_session, finish_login_challenge,
                          start_login_challenge)
from ..validation import normalize_username

auth_bp = Blueprint('auth', __name__)

render_privacy_markdown = create_markdown(escape=True)


@auth_bp.context_processor
def auth_page_options():
    return {
        'privacy_enabled': request.endpoint in {'auth.login', 'auth.login_totp'} and privacy_enabled(),
        'imprint_enabled': request.endpoint in {'auth.login', 'auth.login_totp', 'auth.register'} and imprint_enabled(),
    }


@auth_bp.get('/datenschutz')
def privacy():
    policy = get_privacy_policy()
    if policy is None or not policy.enabled:
        abort(404)
    return render_template('privacy.html', policy_html=Markup(render_privacy_markdown(policy.markdown)))


@auth_bp.get('/impressum')
def imprint():
    notice = db.session.scalar(db.select(Imprint).where(Imprint.id == 1, Imprint.enabled.is_(True)))
    if notice is None:
        abort(404)
    return render_template('imprint.html', notice=notice)


def privacy_version(policy):
    if policy is not None and policy.enabled:
        return sha256(policy.markdown.encode('utf-8')).hexdigest()
    return None


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    policy = get_policy()
    paths = REGISTRATION_MODES[policy.mode if policy else 'open']
    path = 'invite' if 'invite' in paths and request.args.get('weg') == 'einladung' else paths[-1]
    username = request.form.get('username', '').strip()
    invitation = request.form.get('invitation', '').strip()

    accepted_privacy = request.form.get('privacy_accepted') == 'yes'
    submitted_privacy = request.form.get('privacy_version')

    def page(error=None, status=200, notice=None):
        privacy_policy = get_privacy_policy()
        version = privacy_version(privacy_policy)
        policy_html = Markup(render_privacy_markdown(privacy_policy.markdown)) if version and not notice else None
        return render_template('auth.html', action='register', error=error, notice=notice,
                               privacy_enabled=version is not None, privacy_version=version, policy_html=policy_html,
                               privacy_accepted=accepted_privacy and submitted_privacy == version,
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
        # Recheck the mode and privacy policy and consume invitations under the same SQLite write lock
        # as account creation. Hashing and SMTP run outside this transaction.
        db.session.connection().exec_driver_sql('BEGIN IMMEDIATE')
        policy = get_policy()
        paths = REGISTRATION_MODES[policy.mode if policy else 'open']
        if path not in paths:
            db.session.rollback()
            path = paths[-1]
            return page('Der Registrierungsweg wurde geändert. Verwende die angezeigte Option.', 403)
        version = privacy_version(get_privacy_policy())
        if version and not accepted_privacy:
            db.session.rollback()
            return page('Bitte bestätige die Datenschutzerklärung, um dich zu registrieren.', 400)
        if version and submitted_privacy != version:
            db.session.rollback()
            return page('Die Datenschutzerklärung ist neu oder wurde geändert. Bitte lies und bestätige die aktuelle Fassung.', 409)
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
                            security=AccountSecurity(session_version=uuid4().hex),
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
        cancel_login_challenge()
        user, wait = authenticate(username, password)
        if wait:
            return render_template('auth.html', action='login', username=username,
                                   error=login_wait_message(wait)), 429, {'Retry-After': str(wait)}
        if user is not None:
            steam_browser_ticket = session.get('steam_browser_ticket')
            remember = bool(request.form.get('remember'))
            if user.security and user.security.secret:
                start_login_challenge(user, remember, steam_browser_ticket)
                return redirect(url_for('auth.login_totp'), code=303)
            return _complete_login(user, remember, steam_browser_ticket)
        return render_template('auth.html', action='login', error='Falscher Benutzername oder Passwort.')
    return render_template('auth.html', action='login')


def _complete_login(user, remember, steam_browser_ticket, identity=None, used_recovery=False):
    establish_session(user, remember, identity, used_recovery)
    if steam_browser_ticket and not user.is_admin:
        return redirect(url_for('steam.account', ticket=steam_browser_ticket))
    return redirect(url_for('main.admin_panel' if user.is_admin else 'main.index'))


@auth_bp.route('/login/totp', methods=['GET', 'POST'])
def login_totp():
    if not session.get('totp_challenge'):
        return redirect(url_for('auth.login'))
    if request.method == 'GET':
        return render_template('auth.html', action='totp')
    if 'cancel' in request.form:
        cancel_login_challenge()
        return redirect(url_for('auth.login'), code=303)
    code = request.form.get('code', '').strip()
    if not 1 <= len(code) <= 64:
        return render_template('auth.html', action='totp', error='Gib einen Authenticator- oder Wiederherstellungscode ein.'), 400
    user, identity, wait, error = finish_login_challenge(code)
    if wait:
        return render_template('auth.html', action='totp', error=login_wait_message(wait)), 429, {'Retry-After': str(wait)}
    if error == LOGIN_EXPIRED:
        return render_template('auth.html', action='login', error=error), 410
    if error:
        return render_template('auth.html', action='totp', error=error), 403
    return _complete_login(user, session.get('totp_remember', False), session.get('steam_browser_ticket'), identity,
                           used_recovery=len(code) > 6)

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
