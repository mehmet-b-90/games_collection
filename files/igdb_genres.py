from time import time
from uuid import uuid4

import requests
from flask import current_app
from sqlalchemy import bindparam, func, or_

from .extensions import db
from .igdb import IGDB_CATEGORY_KEYS, IGDB_GENRE_FIELDS, get_igdb_credentials, igdb_category_names, log_upstream_failure
from .import_support import begin_write
from .models import Game, GameGenreRefresh

BACKFILL_VERSION = '0.60'
BATCH_SIZE = 200
LEASE_SECONDS = 60


def collection_genres(user_id):
    # Compatibility with the previous recommendation dialog. Read from the games.
    rows = db.session.execute(db.select(Game.igdb_id, Game.genres)
                              .where(Game.user_id == user_id, Game.igdb_id > 0)).all()
    return {igdb_id: names for igdb_id, names in rows if names is not None}, all(names is not None for _, names in rows)


def _backfill_allowed(state):
    return current_app.config['APP_VERSION'] == BACKFILL_VERSION and (state is None or not state.themes_completed_060)


def _missing_categories():
    return or_(Game.genres.is_(None), Game.themes.is_(None))


def _missing_games(user_id, backfill):
    query = db.select(Game.id, Game.igdb_id).where(Game.user_id == user_id, Game.igdb_id > 0, _missing_categories())
    return query if backfill else query.where(Game.genre_lookup_pending.is_(True))


def genre_work(user_id):
    state = db.session.get(GameGenreRefresh, user_id)
    return {'backfill': _backfill_allowed(state), 'pending': db.session.scalar(_missing_games(user_id, False).limit(1)) is not None}


def refresh_genres(user_id, allow_backfill):
    begin_write()
    state = db.session.get(GameGenreRefresh, user_id)
    now = time()
    if state is not None and state.lease_until > now:
        db.session.rollback()
        return 'running'

    backfill = allow_backfill and _backfill_allowed(state)
    query = _missing_games(user_id, backfill)
    batch = db.session.execute(query.order_by(Game.id).limit(BATCH_SIZE)).all()
    if not batch and not backfill:
        db.session.rollback()
        return 'complete'
    if state is None:
        state = GameGenreRefresh(user_id=user_id)
        db.session.add(state)
    if not batch:
        state.completed_060 = True
        state.themes_completed_060 = True
        db.session.commit()
        return 'complete'

    # A short, durable lease coordinates web and Android across server workers.
    # Never keep SQLite's write lock while contacting IGDB.
    lease = uuid4().hex
    state.lease = lease
    state.lease_until = now + LEASE_SECONDS
    db.session.commit()
    categories_by_id = lookup_genres_and_themes([igdb_id for _, igdb_id in batch])

    begin_write()
    state = db.session.get(GameGenreRefresh, user_id)
    if state is None or state.lease != lease:
        db.session.rollback()
        return 'running'
    state.lease = None
    state.lease_until = 0
    if categories_by_id is None:
        db.session.commit()
        return 'unavailable'

    # Restrict each update to the original owner and IGDB link. This metadata
    # write leaves the editor version alone and never changes personal fields.
    statement = Game.__table__.update().where(Game.id == bindparam('row_id'), Game.user_id == user_id,
                                              Game.igdb_id == bindparam('lookup_id'), _missing_categories())
    db.session.execute(statement.values(genres=func.coalesce(Game.genres, bindparam('genre_names', type_=Game.genres.type)),
                                        themes=func.coalesce(Game.themes, bindparam('theme_names', type_=Game.themes.type)),
                                        genre_lookup_pending=False), [
        {'row_id': game_id, 'lookup_id': igdb_id, 'genre_names': categories_by_id[igdb_id]['genres'],
         'theme_names': categories_by_id[igdb_id]['themes']} for game_id, igdb_id in batch
    ])
    more = db.session.scalar(query.limit(1)) is not None
    if backfill and not more:
        state.completed_060 = True
        state.themes_completed_060 = True
    db.session.commit()
    return 'more' if more else 'complete'


def lookup_genres_and_themes(game_ids):
    credentials = get_igdb_credentials()
    if not credentials:
        return None
    headers = {'Client-ID': credentials['client_id'], 'Authorization': 'Bearer ' + credentials['access_token']}
    try:
        return fetch_genres_and_themes(game_ids, headers)
    except (requests.RequestException, ValueError) as error:
        log_upstream_failure('IGDB-Abruf von Genres und Themen fehlgeschlagen', error)
        return None


def assign_game_categories(game, igdb_id):
    result = lookup_genres_and_themes([igdb_id]) if igdb_id is not None else None
    categories = result[igdb_id] if result is not None else {}
    game.genres = categories.get('genres')
    game.themes = categories.get('themes')
    game.genre_lookup_pending = igdb_id is not None and result is None


def fetch_genres_and_themes(game_ids, headers):
    where = ','.join(map(str, game_ids))
    response = requests.post('https://api.igdb.com/v4/games', headers=headers, timeout=8,
                             data=f'fields id,{IGDB_GENRE_FIELDS}; where id = ({where}); limit {len(game_ids)};')
    response.raise_for_status()
    records = response.json()
    if not isinstance(records, list):
        raise ValueError('Invalid IGDB games response')
    categories_by_id = {game_id: {field: [] for field in IGDB_CATEGORY_KEYS} for game_id in game_ids}
    seen = set()
    for record in records:
        game_id = record.get('id') if isinstance(record, dict) else None
        if type(game_id) is not int or game_id not in categories_by_id or game_id in seen:
            raise ValueError('Invalid IGDB genre game ID')
        seen.add(game_id)
        categories_by_id[game_id] = {field: igdb_category_names(record, field) for field in IGDB_CATEGORY_KEYS}
    return categories_by_id
