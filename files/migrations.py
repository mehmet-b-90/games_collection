"""Transactional SQLite data migrations; never recreate existing tables."""
from .extensions import db
from .models import PLAYTIME_CONSTRAINT

COPIES_MIGRATION = '2026_11_game_copies'
COPY_ADDONS_MIGRATION = '2026_12_game_copy_addons'
ADMIN_COLLECTION_MIGRATION = '2026_12_admin_collection'


def migrate_game_copies():
    # Serialize schema creation as well as the backfill. Explicit BEGIN also makes
    # SQLite DDL transactional (the driver's legacy transaction mode does not).
    with db.engine.connect() as connection:
        connection.exec_driver_sql('BEGIN IMMEDIATE')
        try:
            db.metadata.create_all(bind=connection)
            done = connection.exec_driver_sql(
                'SELECT name FROM schema_migration WHERE name = ?', (COPIES_MIGRATION,)
            ).first()
            if done is None:
                # No guessing if an unmarked, partially imported schema is present.
                if connection.exec_driver_sql('SELECT 1 FROM game_copy LIMIT 1').first():
                    raise RuntimeError('Exemplarmigration: Exemplare ohne Migrationsbeleg vorhanden. '
                                       'Datenbank vor dem Start prüfen; keine Daten geändert.')
                connection.exec_driver_sql('''
                    INSERT INTO game_copy (game_id, platform, format, edition)
                    SELECT p.game_id, p.platform, g.format, ''
                    FROM game_platform_ownership p JOIN game g ON g.id = p.game_id
                    ORDER BY p.id
                ''')
                connection.exec_driver_sql('INSERT INTO schema_migration (name) VALUES (?)', (COPIES_MIGRATION,))
            copied_addons = connection.exec_driver_sql(
                'INSERT INTO schema_migration (name) VALUES (?) ON CONFLICT (name) DO NOTHING',
                (COPY_ADDONS_MIGRATION,),
            )
            if copied_addons.rowcount:
                connection.exec_driver_sql('''
                    INSERT INTO game_copy_addon (copy_id, addon_id)
                    SELECT c.id, a.addon_id
                    FROM game_addon AS a JOIN game_copy AS c ON c.game_id = a.game_id
                ''')
                connection.exec_driver_sql('''
                    DELETE FROM game_addon
                    WHERE EXISTS (SELECT 1 FROM game_copy WHERE game_copy.game_id = game_addon.game_id)
                ''')
            connection.commit()
        except Exception:
            connection.rollback()
            raise


def migrate_game_playtime():
    with db.engine.connect() as connection:
        connection.exec_driver_sql('BEGIN IMMEDIATE')
        try:
            columns = connection.exec_driver_sql('PRAGMA table_info(game)')
            if not any(column[1] == 'playtime_minutes' for column in columns):
                connection.exec_driver_sql(
                    'ALTER TABLE game ADD COLUMN playtime_minutes INTEGER '
                    f'CONSTRAINT playtime_range CHECK ({PLAYTIME_CONSTRAINT})'
                )
            connection.commit()
        except Exception:
            connection.rollback()
            raise


def migrate_game_genres():
    with db.engine.connect() as connection:
        connection.exec_driver_sql('BEGIN IMMEDIATE')
        try:
            columns = {column[1] for column in connection.exec_driver_sql('PRAGMA table_info(game)')}
            if 'genres' not in columns:
                connection.exec_driver_sql('ALTER TABLE game ADD COLUMN genres JSON')
            if 'genre_lookup_pending' not in columns:
                connection.exec_driver_sql('ALTER TABLE game ADD COLUMN genre_lookup_pending BOOLEAN NOT NULL DEFAULT 0')
            if 'themes' not in columns:
                connection.exec_driver_sql('ALTER TABLE game ADD COLUMN themes JSON')
                # The earlier 0.60 build added the IGDB theme Action to genres.
                connection.exec_driver_sql('''
                    UPDATE game SET genres = (
                        SELECT json_group_array(value) FROM json_each(game.genres) WHERE value <> 'Action'
                    ) WHERE EXISTS (SELECT 1 FROM json_each(game.genres) WHERE value = 'Action')
                ''')
            refresh_columns = {column[1] for column in connection.exec_driver_sql('PRAGMA table_info(game_genre_refresh)')}
            if 'themes_completed_060' not in refresh_columns:
                connection.exec_driver_sql('ALTER TABLE game_genre_refresh ADD COLUMN themes_completed_060 BOOLEAN NOT NULL DEFAULT 0')
            connection.commit()
        except Exception:
            connection.rollback()
            raise


def migrate_admin_collection():
    with db.engine.connect() as connection:
        connection.exec_driver_sql('BEGIN IMMEDIATE')
        try:
            marker = connection.exec_driver_sql(
                'INSERT INTO schema_migration (name) VALUES (?) ON CONFLICT (name) DO NOTHING',
                (ADMIN_COLLECTION_MIGRATION,),
            )
            if marker.rowcount:
                # The operator authorized clearing the named Admin account only.
                # Related rows follow the existing game foreign-key cascades.
                connection.exec_driver_sql('''
                    DELETE FROM game
                    WHERE user_id IN (SELECT id FROM user WHERE is_admin = 1 AND username_key = ?)
                ''', ('admin',))
            connection.commit()
        except Exception:
            connection.rollback()
            raise
