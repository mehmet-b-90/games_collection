"""PlayStation import API shared by Web and Android."""
from flask import Blueprint, request
from flask_login import current_user, login_required

from ..database import api_error, commit_changes
from ..extensions import db
from ..import_support import PREVIEW_TOKEN_PATTERN
from ..playstation import MAX_TITLES, PLATFORMS, TROPHY_ID, PlayStationError, import_blocker
from ..playstation_import import CONFLICT, apply_preview, prepare_preview, refresh_trophies, trophy_details

playstation_bp = Blueprint('playstation', __name__, url_prefix='/api/playstation')


@playstation_bp.before_request
def check_configuration():
    blocker = import_blocker()
    if blocker == 'configuration':
        return api_error('Der PlayStation-Import ist auf diesem Server noch nicht eingerichtet.', 503)
    if blocker == 'connection':
        return api_error('Für den PlayStation-Import ist eine HTTPS-Verbindung erforderlich.', 403)


@playstation_bp.post('/preview')
@login_required
def preview():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != {'npsso'}:
        return api_error('Für die Vorschau wird ein PlayStation-Sitzungscode erwartet.')
    try:
        result = prepare_preview(current_user.id, data['npsso'])
    except PlayStationError as error:
        db.session.rollback()
        return api_error(str(error), error.status)
    return commit_changes() or result


def _selection(value, maximum):
    if not isinstance(value, list) or len(value) > maximum or any(type(item) is not int or item < 1 for item in value):
        return None
    result = set(value)
    return result if len(result) == len(value) else None


@playstation_bp.post('/import')
@login_required
def apply_import():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != {'preview_id', 'selected', 'replace'}:
        return api_error('Eine Vorschau und die ausgewählten Spiele werden erwartet.')
    token = data['preview_id']
    selected = _selection(data['selected'], MAX_TITLES * 2)
    replace = _selection(data['replace'], len(selected or ()))
    if (not isinstance(token, str) or not PREVIEW_TOKEN_PATTERN.fullmatch(token) or not selected
            or replace is None or replace - selected):
        return api_error('Die Auswahl für den PlayStation-Import ist ungültig.')
    try:
        count = apply_preview(current_user.id, token, selected, replace)
    except PlayStationError as error:
        db.session.rollback()
        return api_error(str(error), error.status)
    return commit_changes(CONFLICT) or {'imported': count}


@playstation_bp.post('/trophies/refresh')
@login_required
def update_trophies():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) not in (set(), {'npsso'}):
        return api_error('Erwartet wird ein leeres JSON-Objekt oder ein PlayStation-Sitzungscode.')
    if 'npsso' in data and not isinstance(data['npsso'], str):
        return api_error('Der PlayStation-Sitzungscode muss Text sein.')
    try:
        result = refresh_trophies(current_user.id, data.get('npsso'))
    except PlayStationError as error:
        db.session.rollback()
        return api_error(str(error), error.status)
    return commit_changes('Die Trophäen konnten wegen eines Konflikts nicht gespeichert werden. Versuche es erneut.') or result


@playstation_bp.get('/games/<int:game_id>/trophies/<platform>/<identifier>')
@login_required
def game_trophies(game_id, platform, identifier):
    if not 0 < game_id <= 2**63 - 1 or platform not in PLATFORMS or not TROPHY_ID.fullmatch(identifier) or request.args:
        return api_error('Ungültige PlayStation-Trophäenabfrage.')
    try:
        trophies = trophy_details(current_user.id, game_id, platform, identifier)
    except PlayStationError as error:
        db.session.rollback()
        return api_error(str(error), error.status)
    return commit_changes(CONFLICT) or {'trophies': trophies}
