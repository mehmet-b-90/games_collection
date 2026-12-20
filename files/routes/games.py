from datetime import datetime, timezone
from hashlib import sha256

import requests
from flask import Blueprint, Response, current_app, jsonify, request
from flask_login import current_user, login_required
from ..database import api_error, commit_changes
from ..config import PLATFORMS
from ..extensions import db
from ..idempotency import idempotent_game_write
from ..igdb import IGDB_GAME_TYPES, get_igdb_token, get_preferred_age_rating, log_upstream_failure
from ..igdb_addons import game_addons, set_unassigned_addons, validate_owned_addons
from ..igdb_genres import assign_game_categories, collection_genres, genre_work, refresh_genres
from ..igdb_playtime import game_time_to_beat
from ..models import Game, GameCover
from ..ownership import copy_addon_changes, legacy_copies, set_copies
from ..playstation import title_key
from ..popscore import IGDB_GAME_FIELDS, PopScoreError, popular_games
from ..validation import validate_game_payload, validate_integer, validate_playtime_status
from .friends import pair_with

games_bp = Blueprint('games', __name__, url_prefix='/api')

@games_bp.get('/games/<int:game_id>/cover/<digest>')
@login_required
def game_cover(game_id, digest):
    if game_id > 2**63 - 1:
        return api_error('Cover nicht gefunden.', 404)
    record = db.session.execute(db.select(GameCover, Game.user_id).join(Game).where(
        GameCover.game_id == game_id, GameCover.digest == digest,
    )).one_or_none()
    if record is None:
        return api_error('Cover nicht gefunden.', 404)
    cover, owner_id = record
    if owner_id != current_user.id:
        friendship = pair_with(owner_id)
        if friendship is None or friendship.status != 'accepted':
            return api_error('Cover nicht gefunden.', 404)
    return Response(cover.data, mimetype='image/jpeg',
                    headers={'X-Content-Type-Options': 'nosniff', 'Cross-Origin-Resource-Policy': 'same-origin'})


def set_custom_cover(game, data):
    if data is None:
        game.custom_cover = None
    else:
        digest = sha256(data).hexdigest()
        if game.custom_cover is None:
            game.custom_cover = GameCover(digest=digest, data=data)
        else:
            game.custom_cover.digest = digest
            game.custom_cover.data = data


def json_object():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None

@games_bp.route('/games', methods=['GET'])
@login_required
def list_games():
    games = Game.query.filter_by(user_id=current_user.id).order_by(Game.id.desc()).all()
    response = jsonify({'api_version': 1, 'games': [game.to_dict() for game in games],
                        'platforms': sorted(PLATFORMS), 'genre_work': genre_work(current_user.id)})
    response.headers['Cache-Control'] = 'no-store'
    return response

@games_bp.get('/games/genres')
@login_required
def list_collection_genres():
    if request.args:
        return api_error('Diese Genreabfrage unterstützt keine Abfrageparameter.')
    genres, complete = collection_genres(current_user.id)
    return jsonify({'genres': genres, 'complete': complete})


@games_bp.post('/games/genres/refresh')
@login_required
def refresh_collection_genres():
    data = json_object()
    if request.args or data is None or set(data) != {'backfill'} or type(data['backfill']) is not bool:
        return api_error('Die Genreabfrage erwartet nur die Angabe zum Nachimport.')
    return jsonify({'state': refresh_genres(current_user.id, data['backfill'])})


@games_bp.route('/discover', methods=['GET'])
@login_required
def discover_games():
    if request.args:
        return api_error('Diese Rangliste unterstützt keine Abfrageparameter.')
    try:
        response = jsonify(popular_games())
    except PopScoreError as error:
        response = current_app.make_response(api_error(str(error), error.status))
    response.headers['Cache-Control'] = 'no-store'
    return response

@games_bp.route('/search', methods=['POST'])
@login_required
def search_igdb():
    data = json_object()
    if data is None or not isinstance(data.get('query'), str):
        return api_error('"query" muss Text sein.')
    unexpected = set(data) - {'query', 'release_year', 'game_type'}
    if unexpected:
        return api_error(f'Unbekannte Felder: {", ".join(sorted(unexpected))}.')
    query = data['query'].strip()
    if not query or len(query) > 200:
        return api_error('"query" muss 1 bis 200 Zeichen lang sein.')
    release_year = data.get('release_year')
    if release_year in (None, ''):
        release_year = None
    else:
        try:
            release_year = validate_integer(release_year, 'release_year', 1900, 2100)
        except ValueError as error:
            return api_error(str(error))
    game_type = data.get('game_type')
    if game_type is not None:
        if type(game_type) is not int or game_type not in IGDB_GAME_TYPES:
            return api_error('"game_type" muss ein gültiger IGDB-Titeltyp (0–14) oder null sein.')
    filters = [f'game_type = {game_type}'] if game_type is not None else []
    client_id = current_app.config['TWITCH_CLIENT_ID']
    if not client_id or not current_app.config['TWITCH_CLIENT_SECRET']:
        return api_error('Die IGDB-Zugangsdaten sind nicht konfiguriert.', 503)
    token = get_igdb_token()
    if not token:
        return api_error('IGDB-Authentifizierung fehlgeschlagen.', 502)
    headers = {'Client-ID': client_id, 'Authorization': f'Bearer {token}'}
    fields = f'fields {IGDB_GAME_FIELDS};'
    if query.isdigit() and release_year is None:
        try:
            igdb_id = validate_integer(query, 'query', 1, 2**63 - 1)
        except ValueError as error:
            return api_error(str(error))
        conditions = ' & '.join([f'id = {igdb_id}'] + filters)
        body = f'where {conditions}; {fields} limit 1;'
    else:
        escaped_query = query.replace('\\', '\\\\').replace('"', '\\"')
        if release_year is not None:
            start = int(datetime(release_year, 1, 1, tzinfo=timezone.utc).timestamp())
            end = int(datetime(release_year + 1, 1, 1, tzinfo=timezone.utc).timestamp())
            filters.append(f'first_release_date >= {start} & first_release_date < {end}')
        where = f' where {" & ".join(filters)};' if filters else ''
        body = f'search "{escaped_query}";{where} {fields} limit 10;'
    try:
        response = requests.post('https://api.igdb.com/v4/games', headers=headers, data=body, timeout=15)
        response.raise_for_status()
        results = response.json()
    except (requests.RequestException, ValueError) as error:
        log_upstream_failure('IGDB-Suche fehlgeschlagen', error)
        return api_error('IGDB-Suche ist derzeit nicht verfügbar.', 502)
    if not isinstance(results, list) or any(not isinstance(game, dict) for game in results):
        log_upstream_failure('IGDB-Suche: ungültige Antwortstruktur')
        return api_error('IGDB hat eine ungültige Antwort geliefert.', 502)
    for game in results:
        game['mapped_age_rating'] = get_preferred_age_rating(game.get('age_ratings', []))
    return jsonify(results)


@games_bp.get('/igdb/playtime/<int:igdb_id>')
@login_required
def igdb_playtime(igdb_id):
    if not 0 < igdb_id <= 2**63 - 1 or request.args:
        return api_error('Ungültige IGDB-Spielzeitabfrage.')
    try:
        times = game_time_to_beat(igdb_id)
    except (requests.RequestException, ValueError) as error:
        log_upstream_failure('IGDB-Spielzeitabruf fehlgeschlagen', error)
        return api_error('IGDB-Spielzeiten sind derzeit nicht verfügbar.', 502)
    return jsonify(times)


@games_bp.get('/igdb/addons/<int:igdb_id>')
@login_required
def igdb_addons(igdb_id):
    if not 0 < igdb_id <= 2**63 - 1 or request.args:
        return api_error('Ungültige IGDB-DLC-Abfrage.')
    try:
        options = game_addons(igdb_id)
    except (requests.RequestException, ValueError, OverflowError, OSError) as error:
        log_upstream_failure('IGDB-DLC-Abruf fehlgeschlagen', error)
        return api_error('DLCs und Erweiterungen sind derzeit nicht verfügbar.', 502)
    response = jsonify({'addons': options})
    response.headers['Cache-Control'] = 'no-store'
    return response


@games_bp.route('/games', methods=['POST'])
@login_required
@idempotent_game_write
def add_game():
    data = json_object()
    if data is None:
        return api_error('Es wird ein JSON-Objekt erwartet.')
    try:
        game_data = validate_game_payload(data, creating=True)
        validate_playtime_status(game_data)
        addon_ids = game_data.pop('owned_addon_ids', None)
        copies = game_data.pop('copies', None)
        validate_copy_addons(game_data.get('igdb_id'), copies, addon_ids)
        if copies and copies[0].get('resolve_unassigned_addons'):
            raise ValueError('Für einen neuen Titel gibt es keine bisherige DLC-Auswahl.')
    except ValueError as error:
        return api_error(str(error))
    if copies is None:
        copies = [{'platform': p, 'format': game_data.get('format', 'Digital'), 'edition': ''}
                  for p in game_data.pop('owned_platform')]
    cover = game_data.pop('custom_cover', None)
    game = Game(user_id=current_user.id, **game_data)
    if game.igdb_id is not None:
        assign_game_categories(game, game.igdb_id)
    if cover is not None:
        set_custom_cover(game, cover)
    if addon_ids is not None and copies:
        copies = [{**copy, 'owned_addon_ids': addon_ids} for copy in copies]
    set_copies(game, copies)
    if not copies and addon_ids:
        set_unassigned_addons(game, addon_ids)
    db.session.add(game)
    error = commit_changes('Dieses IGDB-Spiel ist bereits in deiner Sammlung.')
    return error or ({'status': 'success'}, 201)


def validate_copy_addons(igdb_id, copies, legacy_addons):
    ids = set(legacy_addons or ())
    for copy in copies or ():
        ids.update(copy.get('owned_addon_ids', ()))
    validate_owned_addons(igdb_id, ids)


@games_bp.route('/games/<int:game_id>', methods=['PUT', 'DELETE'])
@login_required
@idempotent_game_write
def manage_game(game_id):
    if game_id > 2**63 - 1:
        return api_error('Das Spiel wurde nicht gefunden.', 404)
    game = db.get_or_404(Game, game_id)
    if game.user_id != current_user.id:
        return api_error('Du hast keine Berechtigung für diese Aktion.', 403)
    if request.method == 'DELETE':
        db.session.delete(game)
        return commit_changes() or {'status': 'deleted'}
    data = json_object()
    if data is None:
        return api_error('Es wird ein JSON-Objekt erwartet.')
    try:
        game_data = validate_game_payload(data)
    except ValueError as error:
        return api_error(str(error))
    expected_version = game_data.pop('version', None)
    if expected_version is None:
        return api_error('Die Versionsnummer des Spiels fehlt.')
    if game.version != expected_version:
        return api_error('Das Spiel wurde zwischenzeitlich geändert. Bitte lade die Seite neu.', 409)
    if not game_data:
        return api_error('Keine Änderungen übermittelt.')
    addon_ids = game_data.pop('owned_addon_ids', None)
    copies = game_data.pop('copies', None)
    clear_copy_addons = game_data.pop('clear_copy_addons', False)
    new_igdb_id = game_data.get('igdb_id', game.igdb_id)
    try:
        validate_playtime_status(game_data, game.status)
        validate_copy_addons(new_igdb_id, copies, addon_ids)
    except ValueError as error:
        return api_error(str(error))
    try:
        if copies is None and ('owned_platform' in game_data or 'format' in game_data):
            copies = legacy_copies(game, game_data)
        copies, unassigned = copy_addon_changes(game, copies, addon_ids,
            title_changed=new_igdb_id != game.igdb_id, clear_copy_addons=clear_copy_addons)
    except ValueError as error:
        return api_error(str(error), 409)
    if new_igdb_id != game.igdb_id:
        assign_game_categories(game, new_igdb_id)
    if 'custom_cover' in game_data:
        set_custom_cover(game, game_data.pop('custom_cover'))
    if (game.playstation is not None and 'igdb_id' in game_data and game_data['igdb_id'] != game.igdb_id
            and (game.igdb_id is not None or title_key(game_data.get('title', game.title)) != title_key(game.title))):
        game.playstation = None
    for key, value in game_data.items():
        setattr(game, key, value)
    if copies is not None:
        set_copies(game, copies)
    if unassigned is not None:
        set_unassigned_addons(game, unassigned)
    # Relationship-only changes must also participate in optimistic locking.
    game.version = expected_version + 1
    return commit_changes('Dieses IGDB-Spiel ist bereits in deiner Sammlung.') or {'status': 'updated'}
