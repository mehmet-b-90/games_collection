"""Prepare and apply a server-owned Steam import preview."""
from secrets import token_urlsafe
from time import time

from sqlalchemy import delete, select

from .extensions import db
from .igdb import IGDB_CATEGORY_KEYS
from .import_support import begin_write, fill_game_categories, missing_game_categories
from .models import Game, SteamAccount, SteamGame, SteamImportPreview
from .ownership import set_copies
from .steam import PREVIEW_SECONDS, SteamError, fetch_library, find_igdb_games
from .validation import MAX_COPIES

STEAM_COPY = {'platform': 'Steam', 'format': 'Digital', 'edition': ''}


def _has_steam_copy(game):
    return any(copy.platform == 'Steam' and copy.format == 'Digital' for copy in game.copies)


def _status_from_minutes(minutes):
    if minutes is None:
        return None
    return 'Gespielt' if minutes > 0 else 'Nicht gespielt'


def prepare_preview(user_id, steam_id):
    library = fetch_library(steam_id)
    metadata = find_igdb_games(library)
    begin_write()
    account = db.session.get(SteamAccount, user_id)
    if account is None or account.steam_id != steam_id:
        raise SteamError('Die Steam-Verbindung wurde geändert. Bitte öffne den Import erneut.', 409)

    games = db.session.scalars(select(Game).where(Game.user_id == user_id)).all()
    by_id = {game.id: game for game in games}
    by_igdb = {game.igdb_id: game for game in games if game.igdb_id is not None}
    links = db.session.scalars(select(SteamGame).where(SteamGame.user_id == user_id)).all()
    linked_games = {link.app_id: by_id[link.game_id] for link in links if link.game_id in by_id}
    occupied = {game.id for game in linked_games.values()}
    entries = []
    for app_id, item in sorted(library.items(), key=lambda pair: (pair[1]['title'].casefold(), pair[0])):
        detail = metadata.get(app_id, {})
        existing = linked_games.get(app_id)
        if existing is None:
            candidate = by_igdb.get(detail.get('igdb_id'))
            if candidate is not None and candidate.id not in occupied:
                existing = candidate
                occupied.add(candidate.id)
            elif candidate is not None:
                detail = {}  # A different Steam AppID already identifies this collection title.
        add_copy = existing is None or not _has_steam_copy(existing)
        playable = existing is None or not add_copy or len(existing.copies) < MAX_COPIES
        status = _status_from_minutes(item['minutes'])
        if existing is not None:
            same_link = existing.igdb_id is not None and detail.get('igdb_id') == existing.igdb_id
            detail = missing_game_categories(existing, detail) if same_link else {}
        entries.append({
            'app_id': app_id, 'title': existing.title if existing else item['title'],
            'minutes': item['minutes'],
            'previous_minutes': existing.playtime_minutes if existing else None,
            'new_status': None if existing and existing.status == status else status,
            'existing': existing is not None, 'add_copy': add_copy, 'can_import': playable,
            'igdb_match': bool(existing.igdb_id if existing else detail.get('igdb_id')),
            'game_id': existing.id if existing else None,
            'version': existing.version if existing else None,
            'metadata': detail,
        })

    now = int(time())
    db.session.execute(delete(SteamImportPreview).where(SteamImportPreview.expires <= now))
    preview = db.session.get(SteamImportPreview, user_id)
    if preview is None:
        preview = SteamImportPreview(user_id=user_id)
        db.session.add(preview)
    preview.token = token_urlsafe(32)
    preview.expires = now + PREVIEW_SECONDS
    preview.entries = entries
    preview.applied_ids = None
    public_fields = ('app_id', 'title', 'minutes', 'previous_minutes', 'new_status',
                     'existing', 'add_copy', 'can_import', 'igdb_match')
    return {
        'preview_id': preview.token,
        'account_name': account.display_name,
        'games': [{field: entry[field] for field in public_fields} for entry in entries],
    }


def apply_preview(user_id, token, app_ids):
    begin_write()
    preview = db.session.get(SteamImportPreview, user_id)
    if preview is None or preview.token != token or preview.expires <= int(time()):
        raise SteamError('Die Vorschau ist abgelaufen. Lade die Steam-Bibliothek erneut.', 409)
    if preview.applied_ids is not None:
        if preview.applied_ids != app_ids:
            raise SteamError('Diese Vorschau wurde bereits importiert. Lade die Steam-Bibliothek erneut.', 409)
        return len(app_ids)

    selected = set(app_ids)
    entries = [entry for entry in preview.entries if entry['app_id'] in selected and entry['can_import']]
    if len(entries) != len(selected):
        raise SteamError('Die Auswahl enthält Spiele, die in dieser Vorschau nicht importiert werden können.', 400)
    existing_ids = [entry['game_id'] for entry in entries if entry['game_id'] is not None]
    games = db.session.scalars(select(Game).where(Game.user_id == user_id, Game.id.in_(existing_ids))).all()
    by_id = {game.id: game for game in games}
    links = db.session.scalars(select(SteamGame).where(SteamGame.user_id == user_id)).all()
    by_app = {link.app_id: link for link in links}

    for entry in entries:
        game_id = entry['game_id']
        game = by_id.get(game_id)
        if game_id is not None and (game is None or game.version != entry['version']):
            raise SteamError('Deine Sammlung wurde seit der Vorschau geändert. Lade die Steam-Bibliothek erneut.', 409)
        minutes = entry['minutes']
        status = _status_from_minutes(minutes)
        metadata = entry['metadata']
        if game is None:
            game = Game(user_id=user_id, title=entry['title'], playtime_minutes=minutes,
                        **{field: value for field, value in metadata.items() if field not in IGDB_CATEGORY_KEYS},
                        status=status or 'Nicht gespielt')
            fill_game_categories(game, metadata)
            set_copies(game, [STEAM_COPY])
            db.session.add(game)
            db.session.add(SteamGame(user_id=user_id, app_id=entry['app_id'], game=game))
        else:
            if metadata:
                fill_game_categories(game, metadata)
            if entry['add_copy']:
                set_copies(game, [copy.to_dict() for copy in game.copies] + [STEAM_COPY])
            changed_time = minutes is not None and minutes != game.playtime_minutes
            changed_status = status is not None and status != game.status
            if changed_time:
                game.playtime_minutes = minutes
            if changed_status:
                game.status = status
            if changed_time or changed_status or entry['add_copy']:
                game.version += 1
            if entry['app_id'] not in by_app:
                db.session.add(SteamGame(user_id=user_id, app_id=entry['app_id'], game=game))

    preview.entries = []
    preview.applied_ids = app_ids
    return len(app_ids)
