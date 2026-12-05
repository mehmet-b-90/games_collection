"""Steam OpenID, the library API and exact Steam AppID lookups in IGDB."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from ipaddress import ip_address
import re
from urllib.parse import urlencode, urlsplit

import requests
from flask import current_app, request, url_for

from .config import MAX_PLAYTIME_MINUTES
from .igdb import get_igdb_credentials, get_preferred_age_rating, log_upstream_failure
from .popscore import IGDB_GAME_FIELDS

OPENID_ENDPOINT = 'https://steamcommunity.com/openid/login'
OPENID_NS = 'http://specs.openid.net/auth/2.0'
IDENTIFIER_SELECT = OPENID_NS + '/identifier_select'
STEAM_IDENTIFIER = re.compile(r'https?://steamcommunity\.com/openid/id/([0-9]{17,20})')
TOKEN_PATTERN = re.compile(r'[A-Za-z0-9_-]{43}')
LINK_SECONDS = 600
PREVIEW_SECONDS = 1800
MAX_LIBRARY_SIZE = 20000


class SteamError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def public_origin():
    value = current_app.config['STEAM_PUBLIC_URL'] or request.host_url
    try:
        parsed = urlsplit(value)
        # Accessing port also checks malformed and out-of-range settings.
        port = parsed.port
    except ValueError:
        raise SteamError('STEAM_PUBLIC_URL muss eine gültige Serveradresse sein.', 503) from None
    local = parsed.hostname in {'localhost', '127.0.0.1', '::1'}
    if not local and current_app.config['STEAM_PUBLIC_URL']:
        try:
            local = ip_address(parsed.hostname).is_private
        except ValueError:
            pass
    if (not parsed.hostname or parsed.username is not None or parsed.password is not None
            or parsed.path not in ('', '/') or parsed.query or parsed.fragment
            or (port is not None and port == 0) or (parsed.scheme != 'https' and not (local and parsed.scheme == 'http'))):
        raise SteamError('Für Steam ist eine HTTPS-Serveradresse erforderlich. '
                         'Setze hinter einem Reverse-Proxy STEAM_PUBLIC_URL.', 503)
    return f'{parsed.scheme}://{parsed.netloc}'


def return_url(origin, token):
    return origin + url_for('steam.callback', state=token)


def openid_login_url(origin, token):
    query = {
        'openid.ns': OPENID_NS,
        'openid.mode': 'checkid_setup',
        'openid.return_to': return_url(origin, token),
        'openid.realm': origin + '/',
        'openid.identity': IDENTIFIER_SELECT,
        'openid.claimed_id': IDENTIFIER_SELECT,
    }
    return f'{OPENID_ENDPOINT}?{urlencode(query)}'


def verify_openid(args, expected_return):
    if any(len(values) != 1 for _, values in args.lists()):
        raise SteamError('Die Steam-Anmeldung enthält mehrdeutige Angaben.', 400)
    parameters = {key: value for key, value in args.items() if key.startswith('openid.')}
    claim = parameters.get('openid.claimed_id', '')
    identity = STEAM_IDENTIFIER.fullmatch(claim)
    signed = set(parameters.get('openid.signed', '').split(','))
    required = {'op_endpoint', 'return_to', 'response_nonce', 'assoc_handle', 'claimed_id', 'identity'}
    if (parameters.get('openid.ns') != OPENID_NS or parameters.get('openid.mode') != 'id_res'
            or parameters.get('openid.op_endpoint') != OPENID_ENDPOINT or identity is None
            or int(identity[1]) > 2**64 - 1
            or parameters.get('openid.identity') != claim or not required <= signed
            or parameters.get('openid.return_to') != expected_return or not parameters.get('openid.sig')
            or any(not parameters.get('openid.' + field) for field in required)):
        raise SteamError('Steam hat die Kontoverknüpfung nicht bestätigt.', 400)
    try:
        timestamp = datetime.strptime(parameters['openid.response_nonce'][:20], '%Y-%m-%dT%H:%M:%SZ')
        nonce_age = (datetime.now(timezone.utc) - timestamp.replace(tzinfo=timezone.utc)).total_seconds()
        if not -60 <= nonce_age <= LINK_SECONDS:
            raise ValueError('Expired OpenID nonce')
    except ValueError:
        raise SteamError('Die Steam-Anmeldung ist abgelaufen. Bitte starte sie erneut.', 400) from None
    try:
        response = requests.post(OPENID_ENDPOINT, data={**parameters, 'openid.mode': 'check_authentication'},
                                 timeout=8, allow_redirects=False)
        if response.status_code != 200:
            response.raise_for_status()
            raise ValueError('Unexpected OpenID status')
    except (requests.RequestException, ValueError) as error:
        log_upstream_failure('Steam-Anmeldung fehlgeschlagen', error)
        raise SteamError('Steam ist für die Anmeldung gerade nicht erreichbar.') from None
    valid = [line.partition(':')[2] for line in response.text.splitlines() if line.startswith('is_valid:')]
    if valid != ['true']:
        raise SteamError('Steam hat die Kontoverknüpfung nicht bestätigt.', 400)
    return identity[1]


def _steam_api(interface, method, params, version=1):
    key = current_app.config['STEAM_WEB_API_KEY']
    if not key:
        raise SteamError('Der Steam-Import ist auf diesem Server noch nicht eingerichtet.', 503)
    try:
        response = requests.get(f'https://api.steampowered.com/{interface}/{method}/v{version}/',
                                params=params, headers={'x-webapi-key': key}, timeout=10, allow_redirects=False)
        if response.status_code != 200:
            response.raise_for_status()
            raise ValueError('Unexpected Steam API status')
        payload = response.json()
        if not isinstance(payload, dict) or not isinstance(payload.get('response'), dict):
            raise ValueError('Invalid Steam response')
        return payload['response']
    except (requests.RequestException, ValueError) as error:
        log_upstream_failure('Steam-Web-API fehlgeschlagen', error)
        raise SteamError('Steam konnte nicht abgefragt werden. Bitte versuche es erneut.') from None


def _label(value, limit):
    return ' '.join(value.replace('\x00', '').split())[:limit] if isinstance(value, str) else ''


def steam_display_name(steam_id):
    try:
        players = _steam_api('ISteamUser', 'GetPlayerSummaries', {'steamids': steam_id}, version=2).get('players')
        if isinstance(players, list):
            for player in players:
                if isinstance(player, dict) and player.get('steamid') == steam_id:
                    name = _label(player.get('personaname'), 150)
                    if name:
                        return name
    except SteamError:
        pass  # The verified identity remains usable when the public profile is unavailable.
    return f'Steam-ID {steam_id}'


def fetch_library(steam_id):
    result = _steam_api('IPlayerService', 'GetOwnedGames', {
        'steamid': steam_id, 'include_appinfo': 1, 'include_played_free_games': 1,
    })
    games = result.get('games', [] if result.get('game_count') == 0 else None)
    if games is None and not result:
        raise SteamError('Steam gibt deine Bibliothek nicht frei. Prüfe, ob deine Spieldetails öffentlich sind.', 403)
    if not isinstance(games, list) or len(games) > MAX_LIBRARY_SIZE:
        raise SteamError('Steam hat eine ungültige oder zu große Bibliothek geliefert.')
    library = {}
    for game in games:
        if not isinstance(game, dict):
            raise SteamError('Steam hat einen ungültigen Bibliothekseintrag geliefert.')
        app_id = game.get('appid')
        if type(app_id) is not int or not 1 <= app_id <= 2**32 - 1 or app_id in library:
            raise SteamError('Steam hat eine ungültige oder doppelte App-ID geliefert.')
        minutes = game.get('playtime_forever')
        library[app_id] = {
            'title': _label(game.get('name'), 200) or f'Steam-App {app_id}',
            'minutes': minutes if type(minutes) is int and 0 <= minutes <= MAX_PLAYTIME_MINUTES else None,
        }
    return library


def _igdb_url(game):
    value = game.get('url')
    return value if (isinstance(value, str) and len(value) <= 500
                     and re.fullmatch(r'https://www\.igdb\.com/games/[a-zA-Z0-9_-]+', value)) else None


def _metadata(game):
    cover = game.get('cover')
    image = cover.get('image_id') if isinstance(cover, dict) else None
    image_url = (f'https://images.igdb.com/igdb/image/upload/t_cover_big/{image}.jpg'
                 if isinstance(image, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}', image) else None)
    year = None
    timestamp = game.get('first_release_date')
    if type(timestamp) is int and -2208988800 <= timestamp < 4133980800:
        year = str(datetime.fromtimestamp(timestamp, timezone.utc).year)

    def names(records, role=None, limit=1000):
        values = []
        for item in records if isinstance(records, list) else []:
            if not isinstance(item, dict):
                continue
            if role:
                if item.get(role) is not True:
                    continue
                item = item.get('company')
            name = _label(item.get('name'), 200) if isinstance(item, dict) else ''
            if name:
                values.append(name)
        return ', '.join(dict.fromkeys(values))[:limit] or None

    return {
        'igdb_id': game['id'], 'igdb_url': _igdb_url(game), 'cover_url': image_url, 'release_date': year,
        'available_platforms': names(game.get('platforms'), limit=2000),
        'developer': names(game.get('involved_companies'), 'developer'),
        'publisher': names(game.get('involved_companies'), 'publisher'),
        'game_engine': names(game.get('game_engines')),
        'age_rating': get_preferred_age_rating(game.get('age_ratings')) or None,
    }


def find_igdb_games(app_ids):
    if not app_ids or not current_app.config['TWITCH_CLIENT_ID'] or not current_app.config['TWITCH_CLIENT_SECRET']:
        return {}
    candidates = defaultdict(dict)
    try:
        credentials = get_igdb_credentials()
        if not credentials:
            raise ValueError('IGDB credentials unavailable')
        headers = {'Client-ID': credentials['client_id'], 'Authorization': 'Bearer ' + credentials['access_token']}
        fields = 'uid,' + ','.join('game.' + field for field in IGDB_GAME_FIELDS.split(',') if field != 'id')
        ids = sorted(app_ids)
        for start in range(0, len(ids), 350):
            batch = {str(app_id): app_id for app_id in ids[start:start + 350]}
            values = ','.join(f'"{uid}"' for uid in batch)
            body = f'fields {fields}; where external_game_source.name = "Steam" & uid = ({values}); limit 500;'
            response = requests.post('https://api.igdb.com/v4/external_games', headers=headers, data=body,
                                     timeout=8, allow_redirects=False)
            if response.status_code != 200:
                response.raise_for_status()
                raise ValueError('Unexpected IGDB status')
            rows = response.json()
            if not isinstance(rows, list) or len(rows) >= 500:
                raise ValueError('Invalid or truncated IGDB records')
            for row in rows:
                if not isinstance(row, dict):
                    raise ValueError('Invalid IGDB Steam record')
                uid, game = row.get('uid'), row.get('game')
                game_id = game.get('id') if isinstance(game, dict) else None
                if isinstance(uid, str) and uid in batch and type(game_id) is int and 0 < game_id <= 2**63 - 1:
                    candidates[batch[uid]][game_id] = game
    except (requests.RequestException, ValueError) as error:
        log_upstream_failure('IGDB-Zuordnung für Steam fehlgeschlagen', error)
        raise SteamError('Steam-Spiele konnten gerade nicht mit IGDB abgeglichen werden. Bitte versuche es erneut.') from None

    unique = {app_id: next(iter(matches.values())) for app_id, matches in candidates.items() if len(matches) == 1}
    counts = Counter(game['id'] for game in unique.values())
    return {app_id: _metadata(game) for app_id, game in unique.items() if counts[game['id']] == 1}
