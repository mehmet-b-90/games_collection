"""Common collection-import helpers."""
from datetime import datetime, timezone
import re

from sqlalchemy import text

from .extensions import db
from .igdb import IGDB_CATEGORY_KEYS, get_preferred_age_rating, igdb_category_names

PREVIEW_TOKEN_PATTERN = re.compile(r'[A-Za-z0-9_-]{43}')


def begin_write():
    # Release the session's earlier read snapshot, then serialize preview and
    # collection writes across both clients and all server workers.
    db.session.rollback()
    db.session.execute(text('BEGIN IMMEDIATE'))


def clean_label(value, limit):
    return ' '.join(value.replace('\x00', '').split())[:limit] if isinstance(value, str) else ''


def _igdb_url(game):
    value = game.get('url')
    return value if (isinstance(value, str) and len(value) <= 500
                     and re.fullmatch(r'https://www\.igdb\.com/games/[a-zA-Z0-9_-]+', value)) else None


def igdb_metadata(game):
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
            name = clean_label(item.get('name'), 200) if isinstance(item, dict) else ''
            if name:
                values.append(name)
        return ', '.join(dict.fromkeys(values))[:limit] or None

    categories = {}
    for field in IGDB_CATEGORY_KEYS:
        try:
            categories[field] = igdb_category_names(game, field)
        except ValueError:
            categories[field] = None

    return {
        'igdb_id': game['id'], 'igdb_url': _igdb_url(game), 'cover_url': image_url, 'release_date': year,
        **categories,
        'available_platforms': names(game.get('platforms'), limit=2000),
        'developer': names(game.get('involved_companies'), 'developer'),
        'publisher': names(game.get('involved_companies'), 'publisher'),
        'game_engine': names(game.get('game_engines')),
        'age_rating': get_preferred_age_rating(game.get('age_ratings')) or None,
    }


def missing_game_categories(game, metadata):
    return {field: metadata[field] for field in IGDB_CATEGORY_KEYS
            if getattr(game, field) is None and metadata.get(field) is not None}


def fill_game_categories(game, metadata):
    for field, names in missing_game_categories(game, metadata).items():
        # A saved import preview may come from the earlier 0.60 build.
        setattr(game, field, [name for name in names if name != 'Action'] if field == 'genres' else names)
    game.genre_lookup_pending = game.igdb_id is not None and (game.genres is None or game.themes is None)
