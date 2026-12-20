"""Account-scoped previews and transactional PlayStation collection updates."""
from base64 import urlsafe_b64encode
from collections import defaultdict
from hashlib import sha256
from json import dumps
from secrets import token_urlsafe
from time import time

from cryptography.fernet import Fernet, InvalidToken
from flask import current_app
from sqlalchemy import delete, select

from .config import MAX_PLAYTIME_MINUTES
from .extensions import db
from .igdb import IGDB_CATEGORY_KEYS
from .import_support import begin_write, fill_game_categories, missing_game_categories
from .models import Game, GameCopy, PlayStationGame, PlayStationImportPreview, PlayStationTrophyAccess
from .ownership import set_copies
from .playstation import (PLATFORMS, PREVIEW_SECONDS, PlayStationClient, PlayStationError,
                          authenticate, find_igdb_games, title_key)
from .validation import MAX_COPIES

CONFLICT = 'Deine Sammlung wurde seit der Vorschau geändert. Lade die PlayStation-Bibliothek erneut.'
EXPIRED = 'Die PlayStation-Vorschau ist abgelaufen. Lade die Bibliothek erneut.'
CODE_REQUIRED = 'Gib deinen PlayStation-Sitzungscode ein, um die Trophäen zu aktualisieren.'
PS_BY_PLATFORM = {name: code for code, name in PLATFORMS.items()}


def _cipher(user_id):
    material = f'games-collection/playstation/{user_id}/{current_app.secret_key}'.encode()
    return Fernet(urlsafe_b64encode(sha256(material).digest()))


def _active_access(user_id, account=None):
    now = int(time())
    query = select(PlayStationImportPreview).where(
        PlayStationImportPreview.user_id == user_id, PlayStationImportPreview.expires > now,
        PlayStationImportPreview.token_expires > now,
    )
    if account is not None:
        query = query.where(PlayStationImportPreview.account == account)
    preview = db.session.scalar(query.order_by(PlayStationImportPreview.token_expires.desc()).limit(1))
    refresh = db.session.get(PlayStationTrophyAccess, user_id)
    if (refresh is not None and refresh.expires > now and account in {None, refresh.account}
            and (preview is None or refresh.expires >= preview.token_expires)):
        access = refresh
    else:
        access = preview
    if access is not None:
        try:
            token = _cipher(user_id).decrypt(access.access, ttl=PREVIEW_SECONDS).decode()
        except InvalidToken:
            return None
        return access.account, PlayStationClient(token)
    return None


def _optional(load, empty, warning, warnings):
    try:
        return load()
    except PlayStationError:
        warnings.append(warning)
        return empty


def _source(item):
    return item['platform'], item['title_id']


def _index(games, account):
    by_igdb = {game.igdb_id: game for game in games if game.igdb_id is not None}
    sources = defaultdict(set)
    names = defaultdict(set)
    for game in games:
        if game.playstation and game.playstation.account == account:
            for item in game.playstation.sources:
                sources[_source(item)].add(game)
        for copy in game.copies:
            if copy.platform in PS_BY_PLATFORM:
                names[(PS_BY_PLATFORM[copy.platform], title_key(game.title))].add(game)
    return by_igdb, sources, names


def _groups(library, matches, games, account):
    by_igdb, by_source, by_name = _index(games, account)
    by_match = defaultdict(set)
    purchases = []
    for item in library:
        match = matches.get(_source(item), {})
        igdb_id = match.get('igdb_id')
        candidates = by_source.get(_source(item), set())
        if not candidates and igdb_id in by_igdb:
            candidates = {by_igdb[igdb_id]}
        if not candidates:
            candidates = {game for game in by_name.get((item['platform'], title_key(item['title'])), set())
                          if not match or game.igdb_id in {None, igdb_id}}
        if match and len(candidates) == 1:
            game = next(iter(candidates))
            if game.igdb_id in {None, igdb_id}:
                by_match[igdb_id].add(game)
        purchases.append((item, match, candidates))

    # A second purchase of the same IGDB game can join an existing entry found
    # by its first purchase, for example when it adds a PS5 copy to a PS4 title.
    groups = {}
    for item, match, candidates in purchases:
        igdb_id = match.get('igdb_id')
        candidates = candidates or by_match.get(igdb_id, set())
        existing = next(iter(candidates)) if len(candidates) == 1 else None
        if existing:
            key = ('game', existing.id)
        elif match:
            key = ('igdb', igdb_id)
        elif item['concept']:
            key = ('concept', item['concept'])
        else:
            key = ('source', _source(item))
        group = groups.setdefault(key, {'existing': existing, 'purchases': [], 'matches': {}, 'ambiguous': False})
        group['purchases'].append(item)
        group['ambiguous'] |= len(candidates) > 1
        if match and (not existing or existing.igdb_id in {None, igdb_id}):
            group['matches'][igdb_id] = match
    for group in groups.values():
        existing, matches = group['existing'], group['matches']
        if existing and existing.igdb_id is None and len(matches) == 1:
            igdb_id = next(iter(matches))
            if igdb_id in by_igdb or by_match[igdb_id] != {existing}:
                matches.clear()
    for game in games:
        if any(copy.platform in PS_BY_PLATFORM for copy in game.copies):
            groups.setdefault(('game', game.id), {'existing': game, 'purchases': [], 'matches': {}, 'ambiguous': False})
    return groups.values()


def _unique_names(groups):
    groups_by_name = defaultdict(set)
    for index, group in enumerate(groups):
        names = defaultdict(set)
        for item in group['purchases']:
            names[item['platform']].add(title_key(item['title']))
        game = group['existing']
        if game:
            for copy in game.copies:
                if copy.platform in PS_BY_PLATFORM:
                    names[PS_BY_PLATFORM[copy.platform]].add(title_key(game.title))
        group['names'] = names
        for platform, titles in names.items():
            for title in titles:
                groups_by_name[(platform, title)].add(index)
    return groups_by_name


def _trophies_by_name(trophies):
    by_name = defaultdict(list)
    for item in trophies:
        by_name[(item['platform'], title_key(item['title']))].append(item)
    return by_name


def _trophy_snapshot(summary):
    return {key: value for key, value in summary.items() if key not in {'title', 'platform'}}


def _entries(groups, account, history, trophies):
    names = _unique_names(groups)
    history_by_name = defaultdict(dict)
    trophies_by_name = _trophies_by_name(trophies)
    for (platform, identifier), item in history.items():
        history_by_name[(platform, title_key(item['title']))][identifier] = item
    entries = []
    for group in groups:
        existing, purchases = group['existing'], group['purchases']
        previous = existing.playstation if existing else None
        old = previous if previous and previous.account == account else None
        sources = {_source(item): item for item in (old.sources if old else [])}
        sources.update({_source(item): {'title_id': item['title_id'], 'platform': item['platform']} for item in purchases})
        snapshots = {PS_BY_PLATFORM[item['platform']]: item for item in old.platforms} if old else {}
        minutes = []
        played = False
        fresh = False
        fresh_trophies = False
        for platform, titles in group['names'].items():
            unique = {(platform, name) for name in titles if len(names[(platform, name)]) == 1}
            identifiers = {identifier for code, identifier in sources if code == platform}
            records = {identifier: history[(platform, identifier)] for identifier in identifiers if (platform, identifier) in history}
            if not identifiers:
                fallback = {identifier: item for key in unique for identifier, item in history_by_name[key].items()}
                if len(fallback) == 1:
                    records = fallback
                    for identifier in records:
                        sources[(platform, identifier)] = {'title_id': identifier, 'platform': platform}
            summaries = {item['id']: item for key in unique for item in trophies_by_name[key]}
            # Multiple same-name sets on one platform cannot be attributed safely.
            summary = next(iter(summaries.values())) if len(summaries) == 1 else None
            fresh_trophies |= summary is not None
            played |= summary is not None or any(item['played'] for item in records.values())
            times = [item['minutes'] for item in records.values() if item['minutes'] is not None]
            platform_time = min(MAX_PLAYTIME_MINUTES, sum(times)) if times else None
            if platform_time is not None:
                minutes.append(platform_time)
            if summary is not None or records:
                fresh = True
                snapshot = snapshots.get(platform, {'platform': PLATFORMS[platform], 'minutes': None, 'trophies': []})
                snapshots[platform] = {**snapshot,
                    'minutes': platform_time if platform_time is not None else snapshot['minutes'],
                    'trophies': [_trophy_snapshot(summary)] if summary else snapshot['trophies']}
        if not purchases and not fresh:
            continue
        platforms = sorted({PLATFORMS[item['platform']] for item in purchases})
        owned_digital = {copy.platform for copy in existing.copies if copy.format == 'Digital'} if existing else set()
        add_platforms = sorted(set(platforms) - owned_digital)
        count = len(existing.copies) if existing else 0
        title = existing.title if existing else purchases[0]['title']
        matches = group['matches']
        metadata = next(iter(matches.values())) if len(matches) == 1 else {}
        cover = metadata.get('cover_url') or next((item['cover_url'] for item in purchases if item.get('cover_url')), None)
        if existing:
            if existing.cover_url:
                cover = None
            categories = missing_game_categories(existing, metadata)
            metadata = {field: value for field, value in metadata.items()
                        if field != 'cover_url' and field not in IGDB_CATEGORY_KEYS and value and not getattr(existing, field)}
            metadata.update(categories)
        entries.append({
            'title': title, 'platforms': platforms or sorted({PLATFORMS[p] for p in group['names'] if p in snapshots}),
            'add_platforms': add_platforms, 'can_import': not group['ambiguous'] and count + len(add_platforms) <= MAX_COPIES,
            'reason': ('Titelzuordnung ist mehrdeutig.' if group['ambiguous'] else
                       'Maximale Exemplaranzahl erreicht.' if count + len(add_platforms) > MAX_COPIES else None),
            'game_id': existing.id if existing else None, 'version': existing.version if existing else None,
            'trophy_signature': _trophy_signature(previous.account, previous.platforms) if previous else None,
            'minutes': min(MAX_PLAYTIME_MINUTES, sum(minutes)) if minutes else None,
            'previous_minutes': existing.playtime_minutes if existing else None, 'played': played,
            'snapshots': [snapshots[key] for key in sorted(snapshots)], 'sources': list(sources.values()),
            'refresh_trophies': fresh_trophies,
            'cover_url': cover,
            'igdb_match': bool((existing and existing.igdb_id) or metadata.get('igdb_id')),
            'metadata': metadata,
        })
    entries.sort(key=lambda entry: (entry['title'].casefold(), entry['platforms']))
    for index, entry in enumerate(entries, start=1):
        entry['id'] = index
    return entries


def prepare_preview(user_id, npsso):
    client, access_expires = authenticate(npsso)
    account, name = client.profile()
    library, skipped = client.library()
    warnings = []
    history = _optional(client.history, {}, 'Die Spielzeit konnte nicht von PlayStation geladen werden.', warnings)
    trophies = _optional(client.trophies, [], 'Die Trophäen konnten nicht von PlayStation geladen werden.', warnings)
    matches = find_igdb_games(library, warnings)
    begin_write()
    games = db.session.scalars(select(Game).where(Game.user_id == user_id)).all()
    groups = list(_groups(library, matches, games, account))
    entries = _entries(groups, account, history, trophies)
    now = int(time())
    db.session.execute(delete(PlayStationImportPreview).where(PlayStationImportPreview.expires <= now))
    db.session.execute(delete(PlayStationTrophyAccess).where(PlayStationTrophyAccess.expires <= now))
    preview = PlayStationImportPreview(user_id=user_id, token=token_urlsafe(32), account=account,
                                      expires=now + PREVIEW_SECONDS, token_expires=access_expires,
                                      access=_cipher(user_id).encrypt(client.token.encode()), entries=entries)
    db.session.add(preview)
    public = ('id', 'title', 'platforms', 'add_platforms', 'can_import', 'reason', 'minutes', 'previous_minutes',
              'refresh_trophies', 'igdb_match')
    return {'preview_id': preview.token, 'account_name': name, 'warnings': warnings, 'skipped': skipped,
            'games': [{**{key: entry[key] for key in public}, 'existing': entry['game_id'] is not None,
                       'add_cover': bool(entry['cover_url']) and entry['game_id'] is not None,
                       'add_metadata': bool(entry['metadata']) and entry['game_id'] is not None} for entry in entries]}


def _conflict_time(entry):
    old, new = entry['previous_minutes'], entry['minutes']
    return old is not None and new is not None and old != new


def _trophy_summaries(snapshots):
    return {f"{PS_BY_PLATFORM[row['platform']]}/{trophy['id']}": trophy
            for row in snapshots for trophy in row['trophies']}


def _trophy_signature(account, snapshots):
    if account is None:
        return None
    data = dumps([account, _trophy_summaries(snapshots)], sort_keys=True, separators=(',', ':'))
    return sha256(data.encode()).hexdigest()


def _store_platforms(link, snapshots):
    if link.platforms == snapshots:
        return False
    if link.platforms is not None:
        previous = _trophy_summaries(link.platforms)
        current = _trophy_summaries(snapshots)
        if previous != current:
            link.trophy_details = {key: value for key, value in link.trophy_details.items()
                                   if key in current and current[key] == previous.get(key)}
    link.platforms = snapshots
    return True


def apply_preview(user_id, token, selected, replace):
    begin_write()
    preview = db.session.get(PlayStationImportPreview, token)
    if preview is None or preview.user_id != user_id or preview.expires <= int(time()):
        raise PlayStationError(EXPIRED, 409)
    value = {'selected': sorted(selected), 'replace': sorted(replace)}
    if preview.applied is not None:
        if preview.applied != value:
            raise PlayStationError('Diese Vorschau wurde bereits übernommen. Lade die Bibliothek erneut.', 409)
        return len(selected)
    entries = [entry for entry in preview.entries if entry['id'] in selected and entry['can_import']]
    if len(entries) != len(selected) or replace - {entry['id'] for entry in entries if _conflict_time(entry)}:
        raise PlayStationError('Die Auswahl für den PlayStation-Import ist ungültig.', 400)
    games = db.session.scalars(select(Game).where(Game.user_id == user_id)).all()
    by_id = {game.id: game for game in games}
    by_igdb, sources, _ = _index(games, preview.account)
    for entry in entries:
        game = by_id.get(entry['game_id'])
        if entry['game_id'] is not None and (game is None or game.version != entry['version']):
            raise PlayStationError(CONFLICT, 409)
        link = game.playstation if game is not None else None
        signature = _trophy_signature(link.account, link.platforms) if link else None
        if 'trophy_signature' in entry and entry['trophy_signature'] != signature:
            raise PlayStationError(CONFLICT, 409)
        if any(sources.get(_source(item), set()) - {game} for item in entry['sources']):
            raise PlayStationError(CONFLICT, 409)
        metadata = entry['metadata']
        igdb_id = metadata.get('igdb_id')
        if igdb_id in by_igdb and by_igdb[igdb_id] != game:
            raise PlayStationError(CONFLICT, 409)
        if game is None:
            game = Game(user_id=user_id, title=entry['title'], status='Nicht gespielt')
            db.session.add(game)
        for field, value in metadata.items():
            if field not in IGDB_CATEGORY_KEYS:
                setattr(game, field, value)
        if igdb_id is not None or any(field in metadata for field in IGDB_CATEGORY_KEYS):
            fill_game_categories(game, metadata)
        if igdb_id is not None:
            by_igdb[igdb_id] = game
        if not game.cover_url and entry.get('cover_url'):
            game.cover_url = entry['cover_url']
        copies = [copy.to_dict() for copy in game.copies]
        if entry['add_platforms']:
            set_copies(game, copies + [{'platform': platform, 'format': 'Digital', 'edition': ''}
                                       for platform in entry['add_platforms']])
        if entry['minutes'] is not None and (game.playtime_minutes is None or entry['id'] in replace):
            game.playtime_minutes = entry['minutes']
        if game.status == 'Nicht gespielt' and (entry['played'] or (entry['minutes'] or 0) > 0):
            game.status = 'Gespielt'
        if game.playstation is None or game.playstation.account != preview.account:
            if game.playstation is None:
                game.playstation = PlayStationGame(account=preview.account)
            else:
                game.playstation.account = preview.account
                game.playstation.platforms = None
            game.playstation.trophy_details = {}
        game.playstation.sources = entry['sources']
        _store_platforms(game.playstation, entry['snapshots'])
        if entry['game_id'] is not None:
            game.version += 1
        for source in entry['sources']:
            sources[_source(source)].add(game)
    preview.entries = []
    preview.applied = value
    return len(entries)


def refresh_trophies(user_id, npsso=None):
    owned = Game.copies.any(GameCopy.platform.in_(tuple(PS_BY_PLATFORM)))
    baseline = {
        game_id: (version, _trophy_signature(account, snapshots))
        for game_id, version, account, snapshots in db.session.execute(
            select(Game.id, Game.version, PlayStationGame.account, PlayStationGame.platforms)
            .outerjoin(PlayStationGame).where(Game.user_id == user_id, owned))
    }
    result = {'checked': len(baseline), 'matched': 0, 'updated': 0, 'changed_during_refresh': 0}
    if not baseline:
        return result
    if npsso is None:
        saved = _active_access(user_id)
        if saved is None:
            raise PlayStationError(CODE_REQUIRED, 428)
        account, client = saved
    else:
        client, expires = authenticate(npsso)
        account = client.account_id()
    try:
        trophies = client.trophies()
    except PlayStationError as error:
        if error.status == 403 and npsso is None:
            raise PlayStationError(CODE_REQUIRED, 428) from None
        raise

    begin_write()
    games = db.session.scalars(select(Game).where(Game.user_id == user_id, owned)).all()
    result['changed_during_refresh'] = len(baseline.keys() - {game.id for game in games})
    _, _, names = _index(games, account)
    by_name = _trophies_by_name(trophies)
    by_id = {(row['platform'], row['id']): row for row in trophies}
    linked_sets = defaultdict(set)
    for game in games:
        if game.playstation is not None and game.playstation.account == account:
            for snapshot in game.playstation.platforms:
                platform = snapshot['platform']
                if platform in {copy.platform for copy in game.copies}:
                    for trophy in snapshot['trophies']:
                        linked_sets[(PS_BY_PLATFORM[platform], trophy['id'])].add(game.id)
    for game in games:
        link = game.playstation
        signature = _trophy_signature(link.account, link.platforms) if link else None
        if (game.version, signature) != baseline.get(game.id):
            result['changed_during_refresh'] += game.id in baseline
            continue
        if link is not None and link.account != account:
            continue
        snapshots = {row['platform']: row for row in link.platforms} if link else {}
        matched = False
        for platform in sorted({copy.platform for copy in game.copies} & PS_BY_PLATFORM.keys()):
            code = PS_BY_PLATFORM[platform]
            row = snapshots.get(platform, {'platform': platform, 'minutes': None, 'trophies': []})
            saved_ids = {trophy['id'] for trophy in row['trophies']}
            candidates = [by_id[(code, identifier)] for identifier in saved_ids
                          if (code, identifier) in by_id and linked_sets[(code, identifier)] == {game.id}]
            key = (code, title_key(game.title))
            if not candidates and not saved_ids and len(names[key]) == 1:
                candidates = [item for item in by_name[key] if not linked_sets[(code, item['id'])]]
            if len(candidates) == 1:
                snapshots[platform] = {**row, 'trophies': [_trophy_snapshot(candidates[0])]}
                matched = True
        if matched:
            result['matched'] += 1
            if link is None:
                link = PlayStationGame(account=account, sources=[], trophy_details={})
                game.playstation = link
            if _store_platforms(link, [snapshots[key] for key in sorted(snapshots)]):
                result['updated'] += 1

    if npsso is not None:
        db.session.execute(delete(PlayStationTrophyAccess).where(PlayStationTrophyAccess.expires <= int(time())))
        access = db.session.get(PlayStationTrophyAccess, user_id)
        if access is None:
            access = PlayStationTrophyAccess(user_id=user_id)
            db.session.add(access)
        if access.expires is None or expires >= access.expires:
            access.account, access.expires = account, expires
            access.access = _cipher(user_id).encrypt(client.token.encode())
    return result


def _trophy_set(user_id, game_id, platform, identifier):
    game = db.session.get(Game, game_id)
    if game is None or game.user_id != user_id or game.playstation is None:
        raise PlayStationError('Trophäen wurden nicht gefunden.', 404)
    owned = {copy.platform for copy in game.copies}
    for item in game.playstation.platforms:
        if item['platform'] == PLATFORMS[platform] and item['platform'] in owned:
            if any(trophy['id'] == identifier for trophy in item['trophies']):
                return game.playstation
    raise PlayStationError('Trophäen wurden nicht gefunden.', 404)


def trophy_details(user_id, game_id, platform, identifier):
    game = _trophy_set(user_id, game_id, platform, identifier)
    key = f'{platform}/{identifier}'
    cached = game.trophy_details.get(key)
    if cached is not None:
        return cached
    account = game.account
    access = _active_access(user_id, account)
    if access is None:
        raise PlayStationError('Aktualisiere die Trophäen in den PlayStation-Einstellungen, um einzelne Trophäen abzurufen.', 409)
    snapshots = game.platforms
    trophies = access[1].trophy_details(identifier, platform)
    begin_write()
    game = _trophy_set(user_id, game_id, platform, identifier)
    if game.account != account or game.platforms != snapshots:
        raise PlayStationError(CONFLICT, 409)
    game.trophy_details = {**game.trophy_details, key: trophies}
    return trophies
