"""Authoritative copies plus a loss-aware projection for older clients."""
from .models import GameCopy, GameCopyAddon, GamePlatformOwnership


def set_copies(game, copies):
    game.copies = [
        GameCopy(platform=copy['platform'], format=copy['format'], edition=copy['edition'],
                 owned_addons=[GameCopyAddon(addon_id=value) for value in sorted(copy.get('owned_addon_ids', ()))])
        for copy in copies
    ]
    platforms = list(dict.fromkeys(copy['platform'] for copy in copies))
    # Reuse rows to avoid unique-constraint races during a relationship flush.
    requested = set(platforms)
    for item in list(game.owned_platforms):
        if item.platform not in requested:
            game.owned_platforms.remove(item)
    existing = {item.platform for item in game.owned_platforms}
    game.owned_platforms.extend(GamePlatformOwnership(platform=p) for p in platforms if p not in existing)
    if copies:
        game.format = copies[0]['format']


def copy_addon_changes(game, copies, legacy_addons, *, title_changed, clear_copy_addons):
    """Preserve selections when a pre-upgrade request cannot describe them."""
    old_copies = [copy.to_dict() for copy in game.copies]
    old_selections = {tuple(copy['owned_addon_ids']) for copy in old_copies}
    has_assigned = any(old_selections)
    explicit = clear_copy_addons or (bool(copies) and all('owned_addon_ids' in copy for copy in copies))
    resolve = bool(copies and copies[0].get('resolve_unassigned_addons'))
    if resolve and (title_changed or not game.unassigned_addons):
        raise ValueError('Die bisherige DLC-Auswahl hat sich geändert. Bitte öffne das Spiel erneut.')
    if title_changed and (has_assigned or game.unassigned_addons) and not explicit and legacy_addons is None:
        raise ValueError('Für diesen Titel sind DLCs gespeichert. Bitte lade die Seite neu und bestätige den Titelwechsel.')

    if legacy_addons is not None:
        if len(old_selections) > 1 or (old_copies and game.unassigned_addons) or (copies == [] and has_assigned):
            raise ValueError('Bitte aktualisiere die App oder lade die Webseite neu, um DLCs je Exemplar zu bearbeiten.')
        target = old_copies if copies is None else copies
        return ([{**copy, 'owned_addon_ids': legacy_addons} for copy in target] if target else copies,
                set() if target else legacy_addons)

    if copies is not None and not explicit and has_assigned:
        previous = [copy.to_dict(include_addons=False) for copy in game.copies]
        requested = [{key: copy[key] for key in ('platform', 'format', 'edition')} for copy in copies]
        if requested != previous:
            raise ValueError('Bitte aktualisiere die App oder lade die Webseite neu, um Exemplare mit DLCs zu bearbeiten.')
        copies = [{**copy, 'owned_addon_ids': copy.get('owned_addon_ids', previous_copy['owned_addon_ids'])}
                  for copy, previous_copy in zip(copies, old_copies)]
    return copies, set() if resolve or title_changed else None


def legacy_copies(game, changes):
    copies = game.copies
    if (not copies or any(copy.edition for copy in copies)
            or len({copy.platform for copy in copies}) != len(copies)
            or len({copy.format for copy in copies}) != 1):
        raise ValueError('Dieser Titel enthält einzelne Exemplare. Bitte aktualisiere die App '
                         'bzw. lade die Webseite neu und bearbeite den Titel erneut. '
                         'Die vorhandenen Exemplare wurden nicht geändert.')
    platforms = changes.pop('owned_platform', [copy.platform for copy in copies])
    format_value = changes.pop('format', game.format)
    return [{'platform': platform, 'format': format_value, 'edition': ''} for platform in platforms]
