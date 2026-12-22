"""Administration actions for server operators."""
from contextlib import closing
from datetime import datetime, timezone
import os
import shutil
import sqlite3
import tempfile
import time
from secrets import token_urlsafe
from uuid import UUID, uuid4

from flask import Blueprint, request, send_file, url_for
from flask_login import current_user, login_required
from sqlalchemy import func
from sqlalchemy.dialects.sqlite import insert

from ..database import api_error, commit_changes, log_exception
from ..extensions import db
from ..imprint import imprint_settings, validate_imprint
from ..models import (AccountSecurity, Game, GameCopy, Imprint, PrivacyPolicy, RegistrationInvite, RegistrationPolicy,
                      RegistrationRequest, User, Wish)
from ..privacy import MAX_PRIVACY_MARKDOWN, get_privacy_policy
from ..registration import (DEFAULT_INVITE_DAYS, MAX_INVITE_DAYS, REGISTRATION_MODES, get_policy, mail_settings,
                            notify_registration_request, send_registration_mail, token_digest)

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


@admin_bp.before_request
@login_required
def require_admin():
    if not current_user.is_admin:
        return api_error('Du hast keine Berechtigung für diese Aktion.', 403)


@admin_bp.get('/overview')
def overview():
    regular_games = (
        db.select(Game.id).join(User, User.id == Game.user_id).where(User.is_admin.is_(False)).cte()
    )
    copies = db.select(func.count()).select_from(GameCopy).join(regular_games, GameCopy.game_id == regular_games.c.id)
    wishes = db.select(func.count()).select_from(Wish).join(User, User.id == Wish.user_id)
    statement = db.select(
        db.select(func.count()).select_from(User).where(User.is_admin.is_(False)).scalar_subquery().label('accounts'),
        db.select(func.count()).select_from(regular_games).scalar_subquery().label('games'),
        copies.where(GameCopy.format == 'Digital').scalar_subquery().label('digital'),
        copies.where(GameCopy.format == 'Physisch').scalar_subquery().label('physical'),
        wishes.where(User.is_admin.is_(False)).scalar_subquery().label('wishes'),
    )
    totals = dict(db.session.execute(statement).mappings().one())
    return {**totals, 'copies': totals['digital'] + totals['physical']}


@admin_bp.route('/imprint', methods=['GET', 'PUT'])
def imprint():
    if request.method == 'GET':
        return imprint_settings()

    try:
        data = validate_imprint(request.get_json(silent=True))
    except ValueError as error:
        return api_error(str(error))
    statement = insert(Imprint).values(id=1, **data)
    db.session.execute(statement.on_conflict_do_update(index_elements=['id'], set_=data))
    return commit_changes() or data


@admin_bp.route('/privacy', methods=['GET', 'PUT'])
def privacy():
    if request.method == 'GET':
        policy = get_privacy_policy()
        return {'enabled': policy.enabled, 'markdown': policy.markdown} if policy else {'enabled': False, 'markdown': ''}

    data = request.get_json(silent=True)
    if (not isinstance(data, dict) or set(data) != {'enabled', 'markdown'}
            or type(data['enabled']) is not bool or not isinstance(data['markdown'], str)):
        return api_error('Der Schalter und die Datenschutzerklärung als Markdown werden erwartet.')
    markdown = data['markdown']
    if (len(markdown) > MAX_PRIVACY_MARKDOWN or '\x00' in markdown
            or any(0xD800 <= ord(character) <= 0xDFFF for character in markdown)):
        return api_error(f'Markdown muss gültiger Text mit höchstens {MAX_PRIVACY_MARKDOWN} Zeichen sein.')
    if data['enabled'] and not markdown.strip():
        return api_error('Gib eine Datenschutzerklärung ein, bevor du sie einschaltest.')
    statement = insert(PrivacyPolicy).values(id=1, **data)
    db.session.execute(statement.on_conflict_do_update(index_elements=['id'], set_=data))
    return commit_changes() or data


@admin_bp.route('/registration', methods=['GET', 'PUT'])
def registration():
    if request.method == 'PUT':
        data = request.get_json(silent=True)
        if (not isinstance(data, dict) or set(data) != {'mode'} or not isinstance(data['mode'], str)
                or data['mode'] not in REGISTRATION_MODES):
            return api_error('Unbekannter Registrierungsmodus.')
        statement = insert(RegistrationPolicy).values(id=1, mode=data['mode'])
        db.session.execute(statement.on_conflict_do_update(index_elements=['id'], set_={'mode': statement.excluded.mode}))
        return commit_changes() or {'mode': data['mode']}

    policy = get_policy()
    active_invites = db.select(RegistrationInvite.id, RegistrationInvite.label, RegistrationInvite.expires_at).where(
        RegistrationInvite.expires_at > int(time.time()),
    ).order_by(RegistrationInvite.expires_at.desc())
    pending = db.select(RegistrationRequest.id, RegistrationRequest.username, RegistrationRequest.created_at,
                        RegistrationRequest.mail_status).order_by(RegistrationRequest.created_at, RegistrationRequest.id)
    return {'mode': policy.mode if policy else 'open', 'smtp_ready': mail_settings() is not None,
            'invites': [{**row, 'id': str(UUID(row['id']))} for row in db.session.execute(active_invites).mappings()],
            'requests': [{**row, 'id': str(UUID(row['id']))} for row in db.session.execute(pending).mappings()]}


@admin_bp.post('/registration/invites')
def create_registration_invite():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) - {'label', 'valid_days'} or not isinstance(data.get('label'), str):
        return api_error('Eine Bezeichnung als Text wird erwartet.')
    label = data['label'].strip()
    if len(label) > 80:
        return api_error('Die Bezeichnung darf höchstens 80 Zeichen lang sein.')
    valid_days = data.get('valid_days', DEFAULT_INVITE_DAYS)
    if type(valid_days) is not int or not 1 <= valid_days <= MAX_INVITE_DAYS:
        return api_error(f'Die Gültigkeit muss in ganzen Tagen zwischen 1 und {MAX_INVITE_DAYS} liegen.')
    now = int(time.time())
    token = token_urlsafe(32)
    db.session.execute(db.delete(RegistrationInvite).where(RegistrationInvite.expires_at <= now))
    policy = get_policy()
    if policy is None or 'invite' not in REGISTRATION_MODES[policy.mode]:
        db.session.rollback()
        return api_error('Aktiviere Einladungen im Registrierungsmodus.', 409)
    expires_at = now + valid_days * 86400
    invite_id = uuid4()
    db.session.add(RegistrationInvite(id=invite_id.hex, token_digest=token_digest(token), label=label, expires_at=expires_at))
    error = commit_changes()
    if error:
        return error
    return {'id': str(invite_id), 'path': f'{url_for("auth.register", weg="einladung")}#{token}', 'expires_at': expires_at}, 201


@admin_bp.delete('/registration/invites/<uuid:invite_id>')
def revoke_registration_invite(invite_id):
    result = db.session.execute(db.delete(RegistrationInvite).where(RegistrationInvite.id == invite_id.hex))
    if not result.rowcount:
        db.session.rollback()
        return api_error('Diese Einladung ist nicht mehr verfügbar.', 404)
    return commit_changes() or {'status': 'revoked'}


@admin_bp.post('/registration/requests/<uuid:pending_id>/<decision>')
def decide_registration_request(pending_id, decision):
    if decision not in {'approve', 'reject'}:
        return api_error('Unbekannte Aktion.', 404)
    pending = db.session.execute(db.delete(RegistrationRequest).where(RegistrationRequest.id == pending_id.hex).returning(
        RegistrationRequest.username, RegistrationRequest.username_key, RegistrationRequest.password,
    )).one_or_none()
    if pending is None:
        db.session.rollback()
        return api_error('Diese Anfrage wurde bereits bearbeitet.', 404)
    if decision == 'approve':
        db.session.add(User(username=pending.username, username_key=pending.username_key,
                            password=pending.password, is_admin=False, security=AccountSecurity(session_version=uuid4().hex)))
    return commit_changes('Der Benutzername ist bereits vergeben. Die Anfrage kann abgelehnt werden.') or {'status': decision}


@admin_bp.post('/registration/requests/<uuid:pending_id>/notify')
def retry_registration_mail(pending_id):
    if db.session.get(RegistrationRequest, pending_id.hex) is None:
        return api_error('Diese Anfrage wurde bereits bearbeitet.', 404)
    status = notify_registration_request(pending_id.hex, mail_settings())
    if status == 'unavailable':
        return api_error('SMTP ist auf dem Server nicht vollständig konfiguriert.', 409)
    if status == 'skipped':
        return api_error('Die Nachricht wurde bereits gesendet oder gerade versucht. Bitte lade die Liste später erneut.', 409)
    if status == 'failed':
        return api_error('Die E-Mail konnte nicht gesendet werden. Prüfe die SMTP-Konfiguration.', 502)
    return {'status': 'sent'}


@admin_bp.post('/registration/smtp-test')
def test_registration_smtp():
    settings = mail_settings()
    if settings is None:
        return api_error('SMTP ist auf dem Server nicht vollständig konfiguriert.', 409)
    if not send_registration_mail(settings, test=True):
        return api_error('Die Testmail konnte nicht gesendet werden. Prüfe SMTP-Zugangsdaten und Verschlüsselung.', 502)
    return {'status': 'sent'}


@admin_bp.post('/backup')
def export_database():
    download = None
    try:
        # SQLite's backup API includes committed WAL data and produces a coherent
        # standalone database while other connections continue using the source.
        with tempfile.TemporaryDirectory(prefix='games-collection-backup-') as directory:
            path = os.path.join(directory, 'database.db')
            deadline = time.monotonic() + 20

            def progress(status, remaining, total):
                if time.monotonic() > deadline:
                    raise TimeoutError('SQLite backup deadline exceeded')

            source = db.engine.raw_connection()
            try:
                with closing(sqlite3.connect(path)) as destination:
                    source.driver_connection.backup(destination, pages=256, progress=progress, sleep=0.05)
            finally:
                source.close()
            # Anonymous temporary file stays open for streaming, and is removed
            # automatically when the WSGI server closes the response iterable.
            download = tempfile.TemporaryFile()
            with open(path, 'rb') as snapshot:
                shutil.copyfileobj(snapshot, download)
            size = download.tell()
            download.seek(0)
        stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d_%H-%M-%S_UTC')
        response = send_file(download, mimetype='application/vnd.sqlite3', as_attachment=True,
                             download_name=f'Games-Collection-Backup-{stamp}.db', conditional=False, etag=False)
        response.content_length = size
        response.headers['X-Content-Type-Options'] = 'nosniff'
        return response
    except (OSError, sqlite3.Error, TimeoutError):
        if download is not None:
            download.close()
        log_exception('Datenbank-Backup fehlgeschlagen')
        return api_error('Das Backup konnte nicht erstellt werden. Bitte versuche es später erneut.', 503)
