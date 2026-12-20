from datetime import datetime, timezone
from time import time

import requests
from sqlalchemy import text

from .extensions import db
from .igdb import get_igdb_credentials, log_upstream_failure
from .models import GameAddon, IgdbAddonCatalog
from .validation import MAX_ADDON_ID

CATALOG_TTL = 24 * 60 * 60


def fetch_addons(game_id):
    credentials = get_igdb_credentials()
    if not credentials:
        raise ValueError('IGDB credentials unavailable')
    headers = {'Client-ID': credentials['client_id'],
               'Authorization': 'Bearer ' + credentials['access_token']}

    def games(query):
        response = requests.post('https://api.igdb.com/v4/games', headers=headers, data=query, timeout=8)
        response.raise_for_status()
        records = response.json()
        if not isinstance(records, list) or any(not isinstance(record, dict) for record in records):
            raise ValueError('Invalid IGDB games response')
        return records

    parent = games(f'fields name,dlcs,expansions; where id = {game_id}; limit 1;')
    if not parent:
        return []
    parent_name = parent[0].get('name')
    kinds = {}
    for field, kind in (('dlcs', 'dlc'), ('expansions', 'expansion')):
        ids = parent[0].get(field, [])
        if not isinstance(ids, list) or any(type(value) is not int or not 0 < value <= MAX_ADDON_ID for value in ids):
            raise ValueError('Invalid IGDB addon IDs')
        kinds.update(dict.fromkeys((value for value in ids if value != game_id), kind))

    entries = {}
    ids = list(kinds)
    for offset in range(0, len(ids), 200):
        batch = ids[offset:offset + 200]
        where = ','.join(map(str, batch))
        for record in games(f'fields name,first_release_date; where id = ({where}); limit {len(batch)};'):
            addon_id = record.get('id')
            name = record.get('name')
            if type(addon_id) is not int or addon_id not in kinds or not isinstance(name, str) or not name.strip():
                raise ValueError('Invalid IGDB addon record')
            name = name.strip()
            if parent_name and isinstance(parent_name, str):
                for separator in (' - ', ': ', ' – '):
                    prefix = parent_name + separator
                    if name.startswith(prefix) and name[len(prefix):].strip():
                        name = name[len(prefix):].strip()
                        break
            timestamp = record.get('first_release_date')
            year = datetime.fromtimestamp(timestamp, timezone.utc).year if type(timestamp) is int else None
            entries[addon_id] = {'id': addon_id, 'title': name, 'kind': kinds[addon_id], 'year': year}
    if entries.keys() != kinds.keys():
        raise ValueError('Incomplete IGDB addon records')

    return sorted(entries.values(), key=lambda entry: (entry['kind'] != 'expansion',
                  entry['year'] is None, entry['year'] or 0, entry['title'].casefold(), entry['id']))


def game_addons(game_id):
    now = int(time())
    catalog = db.session.get(IgdbAddonCatalog, game_id)
    if catalog is not None and now - catalog.checked_at < CATALOG_TTL:
        return catalog.options()
    fallback = catalog.options() if catalog is not None else None
    db.session.rollback()
    try:
        entries = fetch_addons(game_id)
    except (requests.RequestException, ValueError, OverflowError, OSError) as error:
        if fallback is None:
            raise
        log_upstream_failure('IGDB-DLC-Abruf fehlgeschlagen, gespeicherter Katalog wird verwendet', error)
        return fallback

    # Keep every verified association for offline writes and for owners whose DLC
    # is later removed from IGDB's active list. Serialize refreshes of that history.
    db.session.execute(text('BEGIN IMMEDIATE'))
    catalog = db.session.get(IgdbAddonCatalog, game_id)
    if catalog is None:
        catalog = IgdbAddonCatalog(igdb_id=game_id, checked_at=0, entries={})
        db.session.add(catalog)
    if catalog.checked_at <= now:
        catalog.checked_at = now
        catalog.active_ids = [entry['id'] for entry in entries]
        catalog.entries = {**catalog.entries, **{str(entry['id']): entry for entry in entries}}
    options = catalog.options()
    db.session.commit()
    return options


def validate_owned_addons(game_id, ids):
    if not ids:
        return
    catalog = db.session.get(IgdbAddonCatalog, game_id) if game_id is not None else None
    if catalog is None or any(str(addon_id) not in catalog.entries for addon_id in ids):
        raise ValueError('Die Auswahl enthält einen DLC, der bei IGDB nicht für dieses Hauptspiel hinterlegt ist.')


def set_unassigned_addons(game, ids):
    current = {item.addon_id for item in game.unassigned_addons}
    game.unassigned_addons[:] = [item for item in game.unassigned_addons if item.addon_id in ids]
    game.unassigned_addons.extend(GameAddon(addon_id=addon_id) for addon_id in sorted(ids - current))
