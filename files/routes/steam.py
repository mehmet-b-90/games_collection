from secrets import compare_digest, token_urlsafe
from time import time

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required
from itsdangerous import BadData, URLSafeTimedSerializer
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError

from ..database import api_error, commit_changes
from ..extensions import db
from ..models import SteamAccount, SteamLinkAttempt
from ..steam import (LINK_SECONDS, MAX_LIBRARY_SIZE, TOKEN_PATTERN, SteamError, openid_login_url,
                     public_origin, return_url, steam_display_name, verify_openid)
from ..import_support import begin_write
from ..steam_import import apply_preview, prepare_preview

steam_bp = Blueprint('steam', __name__)


def _browser_ticket():
    return URLSafeTimedSerializer(current_app.secret_key, salt='steam-android-browser-v1')


def _ticket_account(ticket):
    try:
        return _browser_ticket().loads(ticket, max_age=LINK_SECONDS)
    except BadData:
        return None


def _result(message, *, browser, error=False):
    flash(message, 'steam-error' if error else 'steam-status')
    return redirect(url_for('steam.account') if browser else url_for('main.index', steam=1))


@steam_bp.get('/steam')
def account():
    ticket = request.args.get('ticket', '')
    wanted_user = _ticket_account(ticket) if ticket else None
    if ticket and wanted_user is None:
        return render_template('steam_account.html', error='Der Link ist abgelaufen. Öffne Steam erneut in der Android-App.'), 400
    if not current_user.is_authenticated:
        if ticket:
            session['steam_browser_ticket'] = ticket
        return redirect(url_for('auth.login'))
    if ticket and wanted_user != current_user.id:
        session['steam_browser_ticket'] = ticket
        return render_template('steam_account.html', wrong_account=True,
                               error='Melde dich im Browser mit demselben Games-Collection-Konto wie in der App an.'), 403
    return render_template('steam_account.html', ticket=ticket, steam_account=db.session.get(SteamAccount, current_user.id))


@steam_bp.post('/steam/connect')
@login_required
def connect():
    browser = request.form.get('view') == 'browser'
    ticket = request.form.get('ticket', '')
    if ticket and _ticket_account(ticket) != current_user.id:
        return _result('Der Link ist abgelaufen oder gehört zu einem anderen Konto. Öffne Steam erneut in der App.',
                       browser=browser, error=True)
    if not current_app.config['STEAM_WEB_API_KEY']:
        return _result('Der Steam-Import ist auf diesem Server noch nicht eingerichtet.', browser=browser, error=True)
    try:
        origin = public_origin()
    except SteamError as error:
        return _result(str(error), browser=browser, error=True)

    user_id = current_user.id
    begin_write()
    if db.session.get(SteamAccount, user_id) is not None:
        return _result('Dieses Konto ist bereits mit Steam verbunden.', browser=browser, error=True)
    now = int(time())
    db.session.execute(delete(SteamLinkAttempt).where(SteamLinkAttempt.expires <= now))
    attempt = db.session.get(SteamLinkAttempt, user_id)
    if attempt is None:
        attempt = SteamLinkAttempt(user_id=user_id)
        db.session.add(attempt)
    state = token_urlsafe(32)
    attempt.token = state
    attempt.expires = now + LINK_SECONDS
    db.session.commit()
    session['steam_link'] = {'state': state, 'user_id': user_id, 'origin': origin, 'browser': browser}
    return redirect(openid_login_url(origin, state))


@steam_bp.get('/steam/callback')
@login_required
def callback():
    pending = session.get('steam_link', {})
    browser = bool(pending.get('browser'))
    state = request.args.get('state', '')
    user_id = current_user.id
    if (pending.get('user_id') != user_id or not TOKEN_PATTERN.fullmatch(state)
            or not compare_digest(state, pending.get('state', ''))):
        return _result('Die Steam-Anmeldung gehört nicht zu dieser Sitzung. Bitte starte sie erneut.', browser=browser, error=True)
    session.pop('steam_link', None)
    attempt = db.session.get(SteamLinkAttempt, user_id)
    if attempt is None or attempt.token != state or attempt.expires <= int(time()):
        return _result('Die Steam-Anmeldung ist abgelaufen. Bitte starte sie erneut.', browser=browser, error=True)
    if request.args.get('openid.mode') == 'cancel':
        return _result('Steam-Anmeldung abgebrochen.', browser=browser)
    try:
        if not current_app.config['STEAM_WEB_API_KEY']:
            raise SteamError('Der Steam-Import ist auf diesem Server noch nicht eingerichtet.', 503)
        steam_id = verify_openid(request.args, return_url(pending['origin'], state))
        name = steam_display_name(steam_id)
    except SteamError as error:
        return _result(str(error), browser=browser, error=True)

    begin_write()
    consumed = db.session.execute(delete(SteamLinkAttempt).where(
        SteamLinkAttempt.user_id == user_id, SteamLinkAttempt.token == state,
        SteamLinkAttempt.expires > int(time()),
    )).rowcount
    if consumed != 1 or db.session.get(SteamAccount, user_id) is not None:
        return _result('Die Steam-Anmeldung ist abgelaufen. Bitte starte sie erneut.', browser=browser, error=True)
    db.session.add(SteamAccount(user_id=user_id, steam_id=steam_id, display_name=name))
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return _result('Dieses Steam-Konto ist bereits mit einem anderen Games-Collection-Konto verknüpft.',
                       browser=browser, error=True)
    return _result('Steam-Konto verbunden.', browser=browser)


@steam_bp.get('/api/steam')
@login_required
def status():
    record = db.session.get(SteamAccount, current_user.id)
    enabled = bool(current_app.config['STEAM_WEB_API_KEY'])
    ticket = _browser_ticket().dumps(current_user.id) if enabled and record is None else None
    return {
        'enabled': enabled,
        'account': {'display_name': record.display_name} if record else None,
        'browser_path': url_for('steam.account', ticket=ticket) if ticket else None,
    }


@steam_bp.delete('/api/steam')
@login_required
def unlink():
    user_id = current_user.id
    begin_write()
    db.session.execute(delete(SteamLinkAttempt).where(SteamLinkAttempt.user_id == user_id))
    db.session.execute(delete(SteamAccount).where(SteamAccount.user_id == user_id))
    session.pop('steam_link', None)
    return commit_changes() or {'status': 'disconnected'}


@steam_bp.post('/api/steam/preview')
@login_required
def preview():
    if request.get_json(silent=True) != {}:
        return api_error('Es wird ein leeres JSON-Objekt erwartet.')
    user_id = current_user.id
    record = db.session.get(SteamAccount, user_id)
    if record is None:
        return api_error('Verbinde zuerst dein Steam-Konto.', 409)
    try:
        data = prepare_preview(user_id, record.steam_id)
    except SteamError as error:
        db.session.rollback()
        return api_error(str(error), error.status)
    return commit_changes() or data


@steam_bp.post('/api/steam/import')
@login_required
def apply_import():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != {'preview_id', 'app_ids'}:
        return api_error('Es werden eine Vorschau und die ausgewählten Spiele erwartet.')
    token, app_ids = data['preview_id'], data['app_ids']
    if (not isinstance(token, str) or not TOKEN_PATTERN.fullmatch(token)
            or not isinstance(app_ids, list) or not 1 <= len(app_ids) <= MAX_LIBRARY_SIZE
            or any(type(app_id) is not int or not 1 <= app_id <= 2**32 - 1 for app_id in app_ids)
            or len(set(app_ids)) != len(app_ids)):
        return api_error('Die Auswahl für den Steam-Import ist ungültig.')
    if not current_app.config['STEAM_WEB_API_KEY']:
        return api_error('Der Steam-Import ist auf diesem Server noch nicht eingerichtet.', 503)
    try:
        count = apply_preview(current_user.id, token, sorted(app_ids))
    except SteamError as error:
        db.session.rollback()
        return api_error(str(error), error.status)
    return commit_changes('Deine Sammlung wurde seit der Vorschau geändert. Lade die Steam-Bibliothek erneut.') or {
        'imported': count,
    }
