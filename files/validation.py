from urllib.parse import urlparse
from .config import MAX_PLAYTIME_MINUTES, PLATFORMS
from .covers import decode_cover

MAX_COPIES = 100
COVER_URL_MAX_LENGTH = 500
PLAYSTATION_COVER_HOSTS = {'image.api.playstation.com', 'gs2-sec.ww.prod.dl.playstation.net'}
COVER_HOSTS = {'images.igdb.com'} | PLAYSTATION_COVER_HOSTS

GAME_TEXT_FIELDS = {
    'title': 200, 'cover_url': COVER_URL_MAX_LENGTH, 'release_date': 50, 'developer': 1000,
    'publisher': 1000, 'game_engine': 1000, 'available_platforms': 2000,
    'igdb_url': 500, 'age_rating': 50,
}
GAME_ALLOWED_FIELDS = set(GAME_TEXT_FIELDS) | {
    'igdb_id', 'owned_platform', 'format', 'rating', 'status', 'version', 'custom_cover', 'copies', 'playtime_minutes',
    'owned_addon_ids', 'clear_copy_addons',
}
MAX_ADDON_ID = 2**53 - 1
VALID_AGE_RATINGS = {
    'USK 0', 'USK 6', 'USK 12', 'USK 16', 'USK 18',
    'PEGI 3', 'PEGI 7', 'PEGI 12', 'PEGI 16', 'PEGI 18',
}

def normalize_username(username):
    return username.strip().casefold()

def validate_text(value, field, maximum, required=False):
    if value is None:
        if required:
            raise ValueError(f'"{field}" ist erforderlich.')
        return None
    if not isinstance(value, str):
        raise ValueError(f'"{field}" muss Text sein.')
    value = value.strip()
    if required and not value:
        raise ValueError(f'"{field}" darf nicht leer sein.')
    if len(value) > maximum:
        raise ValueError(f'"{field}" darf höchstens {maximum} Zeichen enthalten.')
    return value or None

def validate_https_url(value, field, allowed_hosts):
    if value is None:
        return None
    try:
        parsed = urlparse(value)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError:
        raise ValueError(f'"{field}" enthält keine gültige HTTPS-Adresse.') from None
    if parsed.scheme != 'https' or hostname not in allowed_hosts or parsed.username is not None or parsed.password is not None or port not in (None, 443):
        raise ValueError(f'"{field}" enthält keine erlaubte HTTPS-Adresse.')
    return value


def validate_integer(value, field, minimum, maximum):
    # Keep numeric strings compatible with existing web clients; reject floats,
    # booleans, Unicode digits and values SQLite cannot bind as INTEGER.
    if type(value) is int:
        number = value
    elif isinstance(value, str) and value.isascii() and value.isdigit() and len(value) <= 19:
        number = int(value)
    else:
        raise ValueError(f'"{field}" muss eine ganze Zahl zwischen {minimum} und {maximum} sein.')
    if not minimum <= number <= maximum:
        raise ValueError(f'"{field}" muss eine ganze Zahl zwischen {minimum} und {maximum} sein.')
    return number

def validate_addon_ids(ids):
    if not isinstance(ids, list) or any(type(value) is not int or not 0 < value <= MAX_ADDON_ID for value in ids):
        raise ValueError('"owned_addon_ids" muss eine Liste positiver IGDB-IDs sein.')
    if len(set(ids)) != len(ids):
        raise ValueError('Ein DLC darf je Exemplar nur einmal ausgewählt werden.')
    return set(ids)


def validate_game_payload(data, creating=False):
    allowed_fields = GAME_ALLOWED_FIELDS - {'version', 'clear_copy_addons'} if creating else GAME_ALLOWED_FIELDS
    unexpected = set(data) - allowed_fields
    if unexpected:
        raise ValueError(f'Unbekannte Felder: {", ".join(sorted(unexpected))}.')
    if creating and 'title' not in data:
        raise ValueError('"title" ist erforderlich.')
    cleaned = {}
    if 'clear_copy_addons' in data:
        if data['clear_copy_addons'] is not True or data.get('copies') != [] or 'owned_addon_ids' in data:
            raise ValueError('Die Bestätigung zum Entfernen aller Exemplare erfordert eine leere Exemplarliste.')
        cleaned['clear_copy_addons'] = True
    if 'owned_addon_ids' in data:
        cleaned['owned_addon_ids'] = validate_addon_ids(data['owned_addon_ids'])
    if 'copies' in data:
        if 'format' in data or 'owned_platform' in data:
            raise ValueError('Exemplare und alte Besitzfelder dürfen nicht gemeinsam übermittelt werden.')
        copies = data['copies']
        if not isinstance(copies, list) or len(copies) > MAX_COPIES:
            raise ValueError(f'"copies" muss eine Liste mit höchstens {MAX_COPIES} Exemplaren sein.')
        cleaned['copies'] = []
        required = {'platform', 'format', 'edition'}
        optional = {'owned_addon_ids', 'resolve_unassigned_addons'}
        for index, copy in enumerate(copies):
            if not isinstance(copy, dict) or not required <= copy.keys() or copy.keys() - required - optional:
                raise ValueError('Jedes Exemplar benötigt Plattform, Format und Ausgabe.')
            if not isinstance(copy['platform'], str) or copy['platform'] not in PLATFORMS:
                raise ValueError('Ungültige Besitzplattform im Exemplar.')
            if not isinstance(copy['format'], str) or copy['format'] not in {'Digital', 'Physisch'}:
                raise ValueError('Das Exemplarformat muss Digital oder Physisch sein.')
            if not isinstance(copy['edition'], str):
                raise ValueError('Die Ausgabe muss Text sein.')
            edition = validate_text(copy['edition'], 'edition', 80) or ''
            copy_data = {**copy, 'edition': edition}
            if 'owned_addon_ids' in copy:
                if 'owned_addon_ids' in cleaned:
                    raise ValueError('DLC-Besitz darf nur je Exemplar oder nach dem bisherigen Format übermittelt werden.')
                copy_data['owned_addon_ids'] = validate_addon_ids(copy['owned_addon_ids'])
            if 'resolve_unassigned_addons' in copy:
                if index != 0 or copy['resolve_unassigned_addons'] is not True or 'owned_addon_ids' not in copy:
                    raise ValueError('Bestätige die bisherige DLC-Auswahl mit dem ersten Exemplar.')
            cleaned['copies'].append(copy_data)
    for field, maximum in GAME_TEXT_FIELDS.items():
        if field in data:
            cleaned[field] = validate_text(data[field], field, maximum, field == 'title')
    release_year = cleaned.get('release_date')
    if release_year is not None:
        if not release_year.isascii() or not release_year.isdigit() or len(release_year) != 4 or not 1900 <= int(release_year) <= 2100:
            raise ValueError('"release_date" muss ein Jahr zwischen 1900 und 2100 sein.')
    age_rating = cleaned.get('age_rating')
    if age_rating is not None and age_rating not in VALID_AGE_RATINGS:
        raise ValueError('"age_rating" enthält keine unterstützte USK- oder PEGI-Freigabe.')
    if 'custom_cover' in data:
        cleaned['custom_cover'] = decode_cover(data['custom_cover'])
    if 'cover_url' in cleaned:
        cleaned['cover_url'] = validate_https_url(cleaned['cover_url'], 'cover_url', COVER_HOSTS)
    if 'igdb_url' in cleaned:
        cleaned['igdb_url'] = validate_https_url(cleaned['igdb_url'], 'igdb_url', {'igdb.com', 'www.igdb.com'})
    if 'format' in data:
        if not isinstance(data['format'], str) or data['format'] not in {'Physisch', 'Digital'}:
            raise ValueError('"format" muss "Physisch" oder "Digital" sein.')
        cleaned['format'] = data['format']
    if 'status' in data:
        if not isinstance(data['status'], str) or data['status'] not in {'Nicht gespielt', 'Gespielt', 'Abgebrochen'}:
            raise ValueError('Ungültiger Spielstatus.')
        cleaned['status'] = data['status']
    if 'owned_platform' in data:
        platforms = data['owned_platform']
        if not isinstance(platforms, str):
            raise ValueError('"owned_platform" muss Text sein.')
        selected = [platform.strip() for platform in platforms.split(',') if platform.strip()]
        if not selected:
            raise ValueError('Mindestens eine Besitzplattform ist erforderlich.')
        invalid = set(selected) - PLATFORMS
        if invalid:
            raise ValueError(f'Ungültige Besitzplattform: {", ".join(sorted(invalid))}.')
        cleaned['owned_platform'] = list(dict.fromkeys(selected))
    elif creating and 'copies' not in data:
        raise ValueError('"owned_platform" ist erforderlich.')
    if 'rating' in data:
        rating = data['rating']
        if rating in (None, ''):
            cleaned['rating'] = None
        else:
            cleaned['rating'] = validate_integer(rating, 'rating', 0, 10)
    if 'playtime_minutes' in data:
        minutes = data['playtime_minutes']
        if minutes is not None and (type(minutes) is not int or not 0 <= minutes <= MAX_PLAYTIME_MINUTES):
            raise ValueError('Die eigene Spielzeit muss in ganzen, nicht negativen Minuten angegeben werden.')
        cleaned['playtime_minutes'] = minutes
    if 'igdb_id' in data:
        igdb_id = data['igdb_id']
        if igdb_id in (None, ''):
            cleaned['igdb_id'] = None
        else:
            cleaned['igdb_id'] = validate_integer(igdb_id, 'igdb_id', 1, 2**63 - 1)
    if not creating and 'version' in data:
        version = data['version']
        cleaned['version'] = validate_integer(version, 'version', 1, 2**63 - 2)
    return cleaned


def validate_playtime_status(changes, current_status='Nicht gespielt'):
    if 'playtime_minutes' in changes and changes.get('status', current_status) != 'Gespielt':
        raise ValueError('Die eigene Spielzeit kann nur bei „Gespielt“ geändert werden.')
