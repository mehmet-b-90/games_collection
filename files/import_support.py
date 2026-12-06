"""Common collection-import helpers."""
from datetime import datetime, timezone
import re

from sqlalchemy import text

from .extensions import db
from .igdb import get_preferred_age_rating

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

    return {
        'igdb_id': game['id'], 'igdb_url': _igdb_url(game), 'cover_url': image_url, 'release_date': year,
        'available_platforms': names(game.get('platforms'), limit=2000),
        'developer': names(game.get('involved_companies'), 'developer'),
        'publisher': names(game.get('involved_companies'), 'publisher'),
        'game_engine': names(game.get('game_engines')),
        'age_rating': get_preferred_age_rating(game.get('age_ratings')) or None,
    }
