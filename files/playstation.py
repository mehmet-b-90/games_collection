"""PlayStation library, play history and trophies via Sony's app endpoints."""
from collections import defaultdict
import json
import re
import unicodedata
from time import time
from urllib.parse import parse_qs, urlsplit

import requests
from flask import current_app, request

from .config import MAX_PLAYTIME_MINUTES
from .igdb import get_igdb_credentials, log_upstream_failure
from .import_support import clean_label, igdb_metadata
from .popscore import IGDB_GAME_FIELDS
from .validation import COVER_URL_MAX_LENGTH, PLAYSTATION_COVER_HOSTS, validate_https_url, validate_text

AUTH_URL = 'https://ca.account.sony.com/api/authz/v3/oauth'
APP_REDIRECT = 'com.scee.psxandroid.scecompcall://redirect'
LIBRARY_URL = 'https://web.np.playstation.com/api/graphql/v1/op'
LIBRARY_HASH = '827a423f6a8ddca4107ac01395af2ec0eafd8396fc7fa204aaf9b7ed2eefa168'
GAMES_URL = 'https://m.np.playstation.com/api/gamelist/v2/users/me/titles'
TROPHY_URL = 'https://m.np.playstation.com/api/trophy/v1'
PROFILE_URL = 'https://m.np.playstation.com/api/userProfile/v1/internal/users'
PLATFORMS = {'PS4': 'PlayStation 4', 'PS5': 'PlayStation 5'}
IGDB_PLATFORM_IDS = {'PS4': 48, 'PS5': 167}
IGDB_PLAYSTATION_STORE = 36
IGDB_LOOKUP_WARNING = 'IGDB-Spieldaten konnten nicht vollständig geladen werden. Lade die Bibliothek erneut, um es noch einmal zu versuchen.'
TITLE_MARKS = str.maketrans('', '', '™®©')
RANKS = ('platinum', 'gold', 'silver', 'bronze')
SERVICES = {'PS4': 'trophy', 'PS5': 'trophy2'}
PAGE_SIZE = 100
MAX_TITLES = 10000
MAX_TROPHIES = 800
PREVIEW_SECONDS = 1800
NPSSO = re.compile(r'[A-Za-z0-9._~-]{64}')
TITLE_ID = re.compile(r'(?:CUSA|PPSA)[0-9]{5}(?:_[0-9]{2})?')
TROPHY_ID = re.compile(r'NPWR[0-9]{5,8}_[0-9]{2}')
DURATION = re.compile(r'P(?:(\d{1,7})D)?(?:T(?:(\d{1,8})H)?(?:(\d{1,8})M)?(?:(\d{1,8})(?:\.\d{1,9})?S)?)?')
BEARER = re.compile(r'[A-Za-z0-9._~+/-]{1,8192}={0,2}')


def _library_cover(image):
    if not isinstance(image, dict):
        return None
    try:
        url = validate_text(image.get('url'), 'cover_url', COVER_URL_MAX_LENGTH)
        return validate_https_url(url, 'cover_url', PLAYSTATION_COVER_HOSTS)
    except ValueError:
        return None


class PlayStationError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def enabled():
    return bool(current_app.config['PLAYSTATION_CLIENT_ID'] and current_app.config['PLAYSTATION_CLIENT_SECRET'])


def secure_connection():
    # A configured reverse proxy must overwrite the scheme header and be the
    # only entry point to the app when it terminates TLS.
    if request.is_secure or (current_app.config['SESSION_COOKIE_SECURE'] and request.headers.get('X-Forwarded-Proto') == 'https'):
        return True
    loopback_host = request.host.split(':', 1)[0] in {'localhost', '127.0.0.1'} or request.host.startswith('[::1]')
    local_port = current_app.config['PLAYSTATION_LOCAL_HTTP_PORT']
    # Container port forwarding may replace the peer address. Only opt in on a
    # separate listener whose host port is published on loopback. WSGI reports
    # the actual socket port independently of the untrusted Host header.
    return loopback_host and (request.remote_addr in {'127.0.0.1', '::1'}
                              or bool(local_port) and request.environ.get('SERVER_PORT') == local_port)


def import_blocker():
    if not enabled():
        return 'configuration'
    if not secure_connection():
        return 'connection'
    return None


def _failure(error, operation):
    log_upstream_failure(f'PlayStation · {operation} fehlgeschlagen', error)
    return PlayStationError(f'PlayStation konnte nicht abgefragt werden ({operation}). Bitte versuche es erneut.')


def _json(response):
    if response.status_code in {401, 403}:
        raise PlayStationError('PlayStation hat die Anmeldung oder den Zugriff abgelehnt. Fordere einen neuen Sitzungscode an.', 403)
    if response.status_code == 429:
        raise PlayStationError('PlayStation hat zu viele Anfragen erhalten. Versuche es später erneut.', 429)
    if response.status_code != 200:
        response.raise_for_status()
        raise ValueError('Unexpected PlayStation status')
    payload = response.json()
    if not isinstance(payload, dict) or payload.get('error') or payload.get('errors'):
        raise ValueError('Invalid PlayStation response')
    return payload


def authenticate(npsso):
    if not isinstance(npsso, str) or not NPSSO.fullmatch(npsso):
        raise PlayStationError('Gib den 64 Zeichen langen PlayStation-Sitzungscode ein.', 400)
    client_id = current_app.config['PLAYSTATION_CLIENT_ID']
    try:
        response = requests.get(AUTH_URL + '/authorize', params={
            'access_type': 'offline', 'client_id': client_id, 'redirect_uri': APP_REDIRECT,
            'response_type': 'code', 'scope': 'psn:mobile.v2.core psn:clientapp',
        }, headers={'Cookie': f'npsso={npsso}'}, timeout=7, allow_redirects=False)
        location = urlsplit(response.headers.get('Location', ''))
        codes = parse_qs(location.query).get('code', [])
        if (response.status_code not in {302, 303} or f'{location.scheme}://{location.netloc}' != APP_REDIRECT
                or location.path not in {'', '/'} or len(codes) != 1 or not BEARER.fullmatch(codes[0])):
            if response.status_code >= 500 or response.status_code == 429:
                _json(response)
            raise PlayStationError('Der PlayStation-Sitzungscode ist ungültig oder abgelaufen.', 403)
        response = requests.post(AUTH_URL + '/token', data={
            'code': codes[0], 'redirect_uri': APP_REDIRECT, 'grant_type': 'authorization_code', 'token_format': 'jwt',
        }, auth=(client_id, current_app.config['PLAYSTATION_CLIENT_SECRET']), timeout=7, allow_redirects=False)
        data = _json(response)
        token, lifetime = data.get('access_token'), data.get('expires_in')
        if not isinstance(token, str) or not BEARER.fullmatch(token) or type(lifetime) is not int or lifetime < 1:
            raise ValueError('Missing PlayStation access token')
    except (requests.RequestException, ValueError) as error:
        raise _failure(error, 'Anmeldung') from None
    return PlayStationClient(token), int(time()) + min(lifetime, PREVIEW_SECONDS)


def title_key(title):
    return _catalog_title(title).casefold()


def _catalog_title(title):
    normalized = unicodedata.normalize('NFKC', title.translate(TITLE_MARKS))
    return ' '.join(normalized.split())


def title_id(value):
    return value.split('_', 1)[0] if isinstance(value, str) and TITLE_ID.fullmatch(value) else None


def play_minutes(value):
    match = DURATION.fullmatch(value) if isinstance(value, str) else None
    if match is None or not any(match.groups()):
        return None
    days, hours, minutes, seconds = (int(part or 0) for part in match.groups())
    total = days * 1440 + hours * 60 + minutes + seconds // 60
    return min(MAX_PLAYTIME_MINUTES, total)


def _list(data, field):
    items = data.get(field) if isinstance(data, dict) else None
    if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
        raise PlayStationError('PlayStation hat eine unerwartete Antwort geliefert.')
    return items


class PlayStationClient:
    def __init__(self, token):
        self.token = token

    def get(self, url, params=None, *, operation='Spiele oder Trophäen laden'):
        headers = {'Authorization': 'Bearer ' + self.token, 'Accept-Language': 'en-US', 'Accept': 'application/json'}
        if url == LIBRARY_URL:
            # Apollo requires this header on bodyless GraphQL requests.
            headers['Apollo-Require-Preflight'] = 'true'
        try:
            return _json(requests.get(url, params=params, headers=headers, timeout=7, allow_redirects=False))
        except (requests.RequestException, ValueError) as error:
            raise _failure(error, operation) from None

    def account_id(self):
        account = self.get(TROPHY_URL + '/users/me/trophySummary', operation='Konto ermitteln').get('accountId')
        if not isinstance(account, str) or not re.fullmatch(r'[0-9]{1,20}', account):
            raise PlayStationError('PlayStation hat das angemeldete Konto nicht bestätigt.')
        return account

    def profile(self):
        account = self.account_id()
        try:
            name = clean_label(self.get(f'{PROFILE_URL}/{account}/profiles', operation='Profil laden').get('onlineId'), 150)
        except PlayStationError:
            name = ''
        return account, name or 'PlayStation Network'

    def library(self):
        library = {}
        excluded = set()
        previous = None
        for start in range(0, MAX_TITLES + PAGE_SIZE, PAGE_SIZE):
            response = self.get(LIBRARY_URL, {
                'operationName': 'getPurchasedGameList',
                'variables': json.dumps({'isActive': True, 'platform': ['ps4', 'ps5'], 'size': PAGE_SIZE,
                                         'start': start, 'sortBy': 'ACTIVE_DATE', 'sortDirection': 'desc'}),
                'extensions': json.dumps({'persistedQuery': {'version': 1, 'sha256Hash': LIBRARY_HASH}}),
            }, operation='Kaufbibliothek laden')
            data = response.get('data')
            result = data.get('purchasedTitlesRetrieve') if isinstance(data, dict) else None
            games = _list(result, 'games')
            signature = [item.get('entitlementId') or item.get('titleId') for item in games]
            if len(games) > PAGE_SIZE or (games and signature == previous) or (start == MAX_TITLES and games):
                raise PlayStationError('PlayStation hat eine unvollständige oder zu große Bibliothek geliefert.')
            previous = signature
            for item in games:
                platform = item.get('platform')
                identifier = title_id(item.get('titleId'))
                title = clean_label(item.get('name'), 200)
                if not isinstance(platform, str) or platform not in PLATFORMS or not identifier or not title:
                    continue
                key = (platform, identifier)
                if item.get('membership') != 'NONE' or item.get('isActive') is False or item.get('isPreOrder') is True:
                    excluded.add(key)
                    continue
                concept = str(item.get('conceptId', ''))
                cover = _library_cover(item.get('image')) or library.get(key, {}).get('cover_url')
                library[key] = {'platform': platform, 'title_id': identifier, 'title': title,
                                'concept': concept if re.fullmatch(r'[0-9]{1,20}', concept) else None,
                                'cover_url': cover}
            if len(games) < PAGE_SIZE:
                return list(library.values()), len(excluded - library.keys())

    def _pages(self, url, field, params=None, maximum=MAX_TITLES):
        offset = 0
        while offset < maximum:
            page = self.get(url, {**(params or {}), 'limit': min(PAGE_SIZE, maximum - offset), 'offset': offset})
            items = _list(page, field)
            if len(items) > min(PAGE_SIZE, maximum - offset):
                raise PlayStationError('PlayStation hat eine zu große Antwort geliefert.')
            yield from items
            next_offset = page.get('nextOffset')
            total = page.get('totalItemCount')
            offset += len(items)
            if type(next_offset) is int and next_offset == offset and items:
                continue
            if type(total) is int and offset < total and items and next_offset is None:
                continue
            if (next_offset is not None and type(next_offset) is not int
                    or type(next_offset) is int and next_offset > 0
                    or type(total) is int and offset < total):
                break
            return
        if type(total) is not int or offset < total or type(next_offset) is int and next_offset > 0:
            raise PlayStationError('PlayStation hat eine unvollständige oder zu große Antwort geliefert.')

    def history(self):
        categories = {'ps4_game': 'PS4', 'ps5_native_game': 'PS5'}
        history = {}
        for item in self._pages(GAMES_URL, 'titles', {'categories': ','.join(categories)}):
            category = item.get('category')
            platform = categories.get(category) if isinstance(category, str) else None
            identifier = title_id(item.get('titleId'))
            title = clean_label(item.get('name'), 200) or clean_label(item.get('localizedName'), 200)
            if platform and identifier and title:
                history[(platform, identifier)] = {
                    'title': title, 'minutes': play_minutes(item.get('playDuration')),
                    'played': (type(item.get('playCount')) is int and item['playCount'] > 0
                               or bool(item.get('lastPlayedDateTime'))),
                }
        return history

    def trophies(self):
        summaries = []
        for item in self._pages(TROPHY_URL + '/users/me/trophyTitles', 'trophyTitles'):
            identifier, progress = item.get('npCommunicationId'), item.get('progress')
            title = clean_label(item.get('trophyTitleName'), 200)
            if (not isinstance(identifier, str) or not TROPHY_ID.fullmatch(identifier) or not title
                    or type(progress) is not int or not 0 <= progress <= 100):
                continue
            earned, defined = (_counts(item.get(field)) for field in ('earnedTrophies', 'definedTrophies'))
            if earned is None or defined is None or any(earned[rank] > defined[rank] for rank in RANKS):
                continue
            platforms = item.get('trophyTitlePlatform')
            for platform in sorted(set(platforms.split(',')) & PLATFORMS.keys()) if isinstance(platforms, str) else []:
                service = item.get('npServiceName')
                if service == SERVICES[platform]:
                    summaries.append({'id': identifier, 'title': title, 'platform': platform, 'progress': progress,
                                      'earned': earned, 'total': sum(defined.values())})
        return summaries

    def trophy_details(self, identifier, platform):
        path = f'/npCommunicationIds/{identifier}/trophyGroups/all/trophies'
        params = {'npServiceName': SERVICES[platform]}
        user = self._pages(TROPHY_URL + '/users/me' + path, 'trophies', params, MAX_TROPHIES)
        states = {item['trophyId']: item for item in user if type(item.get('trophyId')) is int}
        definitions = self._pages(TROPHY_URL + path, 'trophies', params, MAX_TROPHIES)
        result = []
        for item in definitions:
            identifier, rank = item.get('trophyId'), item.get('trophyType')
            if type(identifier) is not int or rank not in RANKS:
                continue
            earned = states.get(identifier, {}).get('earned') is True
            hidden = item.get('trophyHidden') is True and not earned
            result.append({'id': identifier, 'rank': rank, 'earned': earned, 'hidden': hidden,
                           'name': 'Versteckte Trophäe' if hidden else clean_label(item.get('trophyName'), 200),
                           'description': '' if hidden else clean_label(item.get('trophyDetail'), 500)})
        return result


def _counts(data):
    if not isinstance(data, dict) or any(type(data.get(rank)) is not int or not 0 <= data[rank] <= MAX_TROPHIES for rank in RANKS):
        return None
    return {rank: data[rank] for rank in RANKS}


def _igdb_batches(endpoint, values, fields, where, headers, warnings):
    values = sorted(set(values))
    for start in range(0, len(values), 75):
        quoted = [json.dumps(value, ensure_ascii=False) for value in values[start:start + 75]]
        query = f'fields {fields}; where {where(quoted)}; limit 500;'
        try:
            response = requests.post(f'https://api.igdb.com/v4/{endpoint}', data=query.encode(), headers=headers,
                                     timeout=7, allow_redirects=False)
            response.raise_for_status()
            rows = response.json()
            if (response.status_code != 200 or not isinstance(rows, list) or len(rows) >= 500
                    or any(not isinstance(row, dict) for row in rows)):
                raise ValueError('Incomplete IGDB response')
        except (requests.RequestException, ValueError) as error:
            log_upstream_failure('IGDB-Zuordnung für PlayStation fehlgeschlagen', error)
            if IGDB_LOOKUP_WARNING not in warnings:
                warnings.append(IGDB_LOOKUP_WARNING)
            return
        yield from rows


def _index_igdb_game(candidates, key, game):
    game_id = game.get('id') if isinstance(game, dict) else None
    if type(game_id) is not int or not 0 < game_id <= 2**63 - 1:
        return
    platforms = game.get('platforms')
    if isinstance(platforms, list):
        platform_ids = {row['id'] for row in platforms if isinstance(row, dict) and type(row.get('id')) is int}
        for platform, platform_id in IGDB_PLATFORM_IDS.items():
            if platform_id in platform_ids:
                candidates[(platform, key)][game_id] = game


def find_igdb_games(library, warnings):
    if not library:
        return {}
    if not current_app.config['TWITCH_CLIENT_ID'] or not current_app.config['TWITCH_CLIENT_SECRET']:
        warnings.append('IGDB ist auf diesem Server noch nicht eingerichtet. Der Import kann keine IGDB-Spieldaten ergänzen.')
        return {}
    credentials = get_igdb_credentials()
    if not credentials:
        warnings.append(IGDB_LOOKUP_WARNING)
        return {}
    headers = {'Client-ID': credentials['client_id'], 'Authorization': 'Bearer ' + credentials['access_token']}
    fields = IGDB_GAME_FIELDS + ',platforms.id'
    concepts = defaultdict(dict)
    external_fields = 'uid,' + ','.join(f'game.{field}' for field in fields.split(','))
    for row in _igdb_batches('external_games', (item['concept'] for item in library if item['concept']),
                             external_fields,
                             lambda values: f'external_game_source = {IGDB_PLAYSTATION_STORE} & uid = ({",".join(values)})',
                             headers, warnings):
        if isinstance(row.get('uid'), str):
            _index_igdb_game(concepts, row['uid'], row.get('game'))

    names = defaultdict(dict)
    unresolved = [item for item in library if (item['platform'], item['concept']) not in concepts]
    for game in _igdb_batches('games', (_catalog_title(item['title']) for item in unresolved),
                              fields, lambda values: '(' + ' | '.join(f'name ~ {value}' for value in values)
                              + ') & platforms = (48,167)', headers, warnings):
        _index_igdb_game(names, title_key(clean_label(game.get('name'), 200)), game)

    matches = {}
    confirmed_concepts = defaultdict(dict)
    for item in library:
        platform = item['platform']
        concept = item['concept']
        candidates = concepts.get((platform, concept), names.get((platform, title_key(item['title'])), {}))
        if len(candidates) == 1:
            matches[(platform, item['title_id'])] = igdb_metadata(next(iter(candidates.values())))
            if concept:
                confirmed_concepts[concept].update(candidates)

    # Store variants can share a concept even when only one name matches IGDB.
    # Apply that match to the other variant only if IGDB lists its platform too.
    sibling_matches = defaultdict(dict)
    for concept, candidates in confirmed_concepts.items():
        if len(candidates) == 1:
            _index_igdb_game(sibling_matches, concept, next(iter(candidates.values())))
    for item in unresolved:
        platform = item['platform']
        source = (platform, item['title_id'])
        candidates = sibling_matches.get((platform, item['concept']))
        if source not in matches and not names.get((platform, title_key(item['title']))) and candidates:
            matches[source] = igdb_metadata(next(iter(candidates.values())))
    return matches
