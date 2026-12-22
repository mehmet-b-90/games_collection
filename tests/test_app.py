from base64 import b64encode
from io import BytesIO
from ipaddress import ip_network
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event
from uuid import uuid4
from unittest.mock import Mock, patch

import pyotp


TEST_DIRECTORY = tempfile.TemporaryDirectory()
os.environ['SECRET_KEY'] = 'test-secret-key'
os.environ['DATABASE_PATH'] = os.path.join(TEST_DIRECTORY.name, 'test.db')

from files.app import (  # noqa: E402
    Game,
    GamePlatformOwnership,
    User,
    app,
    db,
    get_preferred_age_rating,
)
from PIL import Image
from sqlalchemy import event
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import generate_password_hash
from files.models import AccountSecurity, GameWriteReceipt, LoginThrottle
from files.database import commit_changes as real_commit_changes
from files.config import PLATFORMS  # noqa: E402

ADMIN_PASSWORD_HASH = generate_password_hash('password1')


class GamesCollectionTestCase(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        with app.app_context():
            db.session.remove()
            db.drop_all()
        TEST_DIRECTORY.cleanup()

    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        with app.app_context():
            db.drop_all()
            db.create_all()
            db.session.add(User(username='Admin', username_key='admin', password=ADMIN_PASSWORD_HASH, is_admin=True))
            db.session.commit()
        self.client = app.test_client()

    def admin_client(self):
        client = app.test_client()
        token = client.get('/api/session').json['csrf_token']
        response = client.post('/login', data={
            'username': 'Admin', 'password': 'password1', 'csrf_token': token,
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, '/admin')
        return client

    def empty_accounts(self):
        with app.app_context():
            db.session.execute(db.delete(User))
            db.session.commit()

    def register(self, username='Tester', password='password1'):
        return self.client.post('/register', data={
            'username': username,
            'password': password,
            'password_confirm': password,
        })

    def add_game(self, title='Testspiel', igdb_id=123):
        return self.client.post('/api/games', json={
            'title': title,
            'owned_platform': 'Steam',
            'format': 'Digital',
            'status': 'Nicht gespielt',
            'rating': '8',
            'igdb_id': igdb_id,
            'igdb_url': f'https://www.igdb.com/games/{title.lower()}',
            'cover_url': 'https://images.igdb.com/igdb/image/upload/test.jpg',
        })

    def friend_accounts(self):
        clients = []
        for name in ('Alice', 'Böb', 'Charlie'):
            client = app.test_client()
            self.assertEqual(client.post('/register', data={
                'username': name, 'password': 'password1', 'password_confirm': 'password1',
            }).status_code, 302)
            clients.append(client)
        return clients

    @patch('files.igdb_addons.get_igdb_credentials', return_value={'client_id': 'test', 'access_token': 'token'})
    @patch('files.igdb_addons.requests.post')
    def test_dlc_catalog_type_deduplication_confirmed_empty_and_cached_fallback(self, post, _credentials):
        from requests import Timeout
        from files.igdb_addons import CATALOG_TTL

        self.assertEqual(self.client.get('/api/igdb/addons/1942').status_code, 401)
        self.register()
        post.return_value.json.side_effect = [
            [{'name': 'Hauptspiel', 'dlcs': [12, 12, 13], 'expansions': [13]}],
            [{'id': 12, 'name': 'Hauptspiel: Zusatz'}, {'id': 13, 'name': 'Hauptspiel - Erweiterung',
                                                      'first_release_date': 1451606400}],
            [{}],
        ]
        path = '/api/igdb/addons/1942'
        expected = {'addons': [
            {'id': 13, 'title': 'Erweiterung', 'kind': 'expansion', 'year': 2016},
            {'id': 12, 'title': 'Zusatz', 'kind': 'dlc', 'year': None},
        ]}
        with patch('files.igdb_addons.time', return_value=2_000_000_000) as now:
            response = self.client.get(path)
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            self.assertEqual(response.json, expected)
            self.assertEqual(self.client.get(path).json, expected)
            for _ in range(2):
                self.assertEqual(self.client.get('/api/igdb/addons/321').json, {'addons': []})
            self.assertEqual(post.call_count, 3)
            self.assertIn('where id = 1942;', post.call_args_list[0].kwargs['data'])
            self.assertIn('where id = (12,13);', post.call_args_list[1].kwargs['data'])
            now.return_value += CATALOG_TTL
            post.side_effect = Timeout('upstream')
            with self.assertLogs(app.logger, level='WARNING'):
                self.assertEqual(self.client.get(path).json, expected)
                self.assertEqual(self.client.get('/api/igdb/addons/456').status_code, 502)
        self.assertEqual(self.client.get('/api/igdb/addons/0').status_code, 400)
        self.assertEqual(self.client.get(path + '?unexpected=1').status_code, 400)

    @patch('files.igdb_addons.fetch_addons')
    def test_dlc_ownership_validation_retries_retirement_and_isolation(self, fetch):
        from files.igdb_addons import CATALOG_TTL
        from files.models import GameAddon

        alice, bob, _ = self.friend_accounts()
        dlc = {'id': 12, 'title': 'Zusatz', 'kind': 'dlc', 'year': None}
        fetch.side_effect = [[dlc], []]
        with patch('files.igdb_addons.time', return_value=2_000_000_000) as now:
            self.assertEqual(alice.get('/api/igdb/addons/1942').json, {'addons': [dlc]})
            now.return_value += CATALOG_TTL
            self.assertEqual(alice.get('/api/igdb/addons/1942').json, {'addons': []})
        self.assertTrue(alice.get('/api/session').json['capabilities']['game_addons'])
        self.assertEqual(alice.post('/api/games', json={'title': 'Witcher', 'igdb_id': 1942, 'copies': [],
                                                      'owned_addon_ids': [12]}).status_code, 201)
        game, = alice.get('/api/games').json['games']
        self.assertEqual(game['igdb_addons'], [dlc])
        self.assertEqual(game['owned_addon_ids'], [12])
        path = f"/api/games/{game['id']}"
        for invalid in (None, '12', [True], [0], [1.5], ['12'], [12, 12], [13]):
            self.assertEqual(alice.put(path, json={'version': 1, 'owned_addon_ids': invalid}).status_code, 400)
        self.assertEqual(alice.put(path, json={'version': 1, 'igdb_id': 321, 'owned_addon_ids': [12]}).status_code, 400)
        self.assertEqual(bob.put(path, json={'version': 1, 'owned_addon_ids': []}).status_code, 403)
        self.assertEqual(bob.post('/api/games', json={'title': 'Witcher', 'igdb_id': 1942, 'copies': []}).status_code, 201)
        self.assertEqual(bob.get('/api/games').json['games'][0]['owned_addon_ids'], [])
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 201)
        self.assertEqual(bob.put('/api/friends/2', json={}).status_code, 200)
        self.assertNotIn('owned_addon_ids', bob.get('/api/friends/2/games').json['games'][0])
        self.assertEqual(alice.put(path, json={'version': 1, 'status': 'Gespielt'}).status_code, 200)
        self.assertEqual(alice.get('/api/games').json['games'][0]['owned_addon_ids'], [12])
        headers = {'Idempotency-Key': str(uuid4())}
        clear = {'version': 2, 'owned_addon_ids': []}
        with patch.object(db.session, 'commit', side_effect=SQLAlchemyError('test')):
            self.assertEqual(alice.put(path, json=clear, headers=headers).status_code, 503)
        self.assertEqual(alice.get('/api/games').json['games'][0]['owned_addon_ids'], [12])
        self.assertEqual(alice.put(path, json=clear, headers=headers).status_code, 200)
        self.assertEqual(alice.put(path, json=clear, headers=headers).headers['Idempotency-Replayed'], '1')
        self.assertEqual(alice.put(path, json=clear).status_code, 409)
        self.assertEqual(alice.get('/api/games').json['games'][0]['igdb_addons'], [])
        self.assertEqual(alice.put(path, json={'version': 3, 'owned_addon_ids': [12]}).status_code, 200)
        self.assertEqual(alice.put(path, json={'version': 4, 'igdb_id': 321}).status_code, 409)
        self.assertEqual(alice.put(path, json={'version': 4, 'igdb_id': 321, 'owned_addon_ids': []}).status_code, 200)
        self.assertEqual(alice.get('/api/games').json['games'][0]['owned_addon_ids'], [])
        self.assertEqual(alice.put(path, json={'version': 5, 'igdb_id': 1942, 'owned_addon_ids': [12]}).status_code, 200)
        self.assertEqual(alice.delete(path).status_code, 200)
        with app.app_context():
            self.assertEqual(GameAddon.query.count(), 0)

    def test_dlc_tables_are_added_to_existing_database(self):
        from files.migrations import migrate_game_copies
        from files.models import GameAddon, IgdbAddonCatalog

        with app.app_context():
            migrate_game_copies()
        self.register()
        self.assertEqual(self.add_game().status_code, 201)
        before = self.client.get('/api/games').json
        with app.app_context():
            GameAddon.__table__.drop(db.engine)
            IgdbAddonCatalog.__table__.drop(db.engine)
            migrate_game_copies()
            migrate_game_copies()
            self.assertEqual(GameAddon.query.count(), 0)
            self.assertEqual(IgdbAddonCatalog.query.count(), 0)
            with db.engine.connect() as connection:
                self.assertEqual(connection.exec_driver_sql('PRAGMA foreign_key_check').fetchall(), [])
                self.assertEqual(connection.exec_driver_sql('PRAGMA integrity_check').scalar(), 'ok')
        self.assertEqual(self.client.get('/api/games').json, before)

    def test_copy_dlc_migration_and_first_copy_offer_are_repeatable(self):
        from files.migrations import COPIES_MIGRATION, migrate_game_copies
        from files.models import GameAddon, GameCopyAddon, IgdbAddonCatalog, SchemaMigration

        self.register()
        copy = dict(platform='Steam', format='Digital', edition='')
        for igdb_id, copies in ((100, [copy, copy]), (200, []), (300, [copy])):
            self.assertEqual(self.client.post('/api/games', json={'title': str(igdb_id),
                'igdb_id': igdb_id, 'copies': copies}).status_code, 201)
        games = {game['igdb_id']: game for game in self.client.get('/api/games').json['games']}
        with app.app_context():
            db.session.add(SchemaMigration(name=COPIES_MIGRATION))
            for game in games.values():
                entry = dict(id=12, title='Zusatz', kind='dlc', year=None)
                db.session.add(IgdbAddonCatalog(igdb_id=game['igdb_id'], checked_at=0,
                                              active_ids=[], entries={'12': entry}))
                db.session.add(GameAddon(game_id=game['id'], addon_id=12))
            db.session.commit()
            GameCopyAddon.__table__.drop(db.engine)
            migrate_game_copies()
            self.assertEqual(GameCopyAddon.query.count(), 3)
            self.assertEqual(GameAddon.query.one().game_id, games[200]['id'])
        migrated = {game['igdb_id']: game for game in self.client.get('/api/games').json['games']}
        self.assertEqual([item['owned_addon_ids'] for item in migrated[100]['copies']], [[12], [12]])
        self.assertEqual(migrated[300]['copies'][0]['owned_addon_ids'], [12])
        self.assertEqual(migrated[200]['copies'], [])
        self.assertEqual(migrated[200]['unassigned_addon_ids'], [12])
        self.assertEqual(migrated[200]['igdb_addons'][0]['title'], 'Zusatz')
        self.assertTrue(all(game['version'] == games[igdb_id]['version'] for igdb_id, game in migrated.items()))

        path = f"/api/games/{games[200]['id']}"
        no_choice = dict(copy, owned_addon_ids=[])
        self.assertEqual(self.client.put(path, json={'version': 1, 'copies': [no_choice]}).status_code, 200)
        pending = next(game for game in self.client.get('/api/games').json['games'] if game['igdb_id'] == 200)
        self.assertEqual(pending['unassigned_addon_ids'], [12])
        offered = dict(copy, owned_addon_ids=[12], resolve_unassigned_addons=True)
        self.assertEqual(self.client.put(path, json={'version': 2, 'copies': [offered, no_choice]}).status_code, 200)
        with app.app_context():
            self.assertEqual(GameAddon.query.count(), 0)
            migrate_game_copies()
            self.assertEqual(GameCopyAddon.query.count(), 4)
            with db.engine.connect() as connection:
                self.assertEqual(connection.exec_driver_sql('PRAGMA foreign_key_check').fetchall(), [])
        saved = next(game for game in self.client.get('/api/games').json['games'] if game['igdb_id'] == 200)
        self.assertEqual(saved['unassigned_addon_ids'], [])
        self.assertEqual([item['owned_addon_ids'] for item in saved['copies']], [[12], []])

    def test_copy_dlc_writes_validate_preserve_and_remove_individual_selections(self):
        from files.models import GameCopyAddon, IgdbAddonCatalog

        alice, bob, _ = self.friend_accounts()
        entry = dict(id=12, title='Zusatz', kind='dlc', year=None)
        with app.app_context():
            db.session.add(IgdbAddonCatalog(igdb_id=100, checked_at=0, active_ids=[], entries={'12': entry}))
            db.session.commit()
        base = dict(platform='Steam', format='Digital', edition='')
        selected = dict(base, owned_addon_ids=[12])
        empty = dict(base, owned_addon_ids=[])
        self.assertTrue(alice.get('/api/session').json['capabilities']['game_copy_addons'])
        self.assertEqual(alice.post('/api/games', json={'title': 'Zweimal', 'igdb_id': 100,
                                                       'copies': [selected, empty]}).status_code, 201)
        game, = alice.get('/api/games').json['games']
        self.assertEqual(game['copies'], [selected, empty])
        path = f"/api/games/{game['id']}"
        for invalid in (None, '12', [True], [12, 12], [13]):
            self.assertEqual(alice.put(path, json={'version': 1, 'copies': [dict(base, owned_addon_ids=invalid)]})
                             .status_code, 400)
        self.assertEqual(alice.put(path, json={'version': 1, 'igdb_id': 123, 'copies': [selected]}).status_code, 400)
        self.assertEqual(alice.put(path, json={'version': 1, 'igdb_id': 123, 'copies': [base]}).status_code, 409)
        self.assertEqual(alice.put(path, json={'version': 1, 'copies': [base]}).status_code, 409)
        self.assertEqual(alice.put(path, json={'version': 1, 'copies': []}).status_code, 409)
        self.assertEqual(alice.put(path, json={'version': 1, 'owned_addon_ids': []}).status_code, 409)
        self.assertEqual(bob.put(path, json={'version': 1, 'copies': [empty]}).status_code, 403)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 201)
        self.assertEqual(bob.put('/api/friends/2', json={}).status_code, 200)
        friends_game = bob.get('/api/friends/2/games').json['games'][0]
        self.assertEqual(friends_game['copies'], [base, base])
        self.assertNotIn('owned_addon_ids', friends_game)
        self.assertNotIn('unassigned_addon_ids', friends_game)
        self.assertEqual(alice.put(path, json={'version': 1, 'copies': [base, base]}).status_code, 200)
        self.assertEqual(alice.get('/api/games').json['games'][0]['copies'], [selected, empty])

        headers = {'Idempotency-Key': str(uuid4())}
        clear = {'version': 2, 'copies': [], 'igdb_id': 123, 'clear_copy_addons': True}
        with patch.object(db.session, 'commit', side_effect=SQLAlchemyError('test')):
            self.assertEqual(alice.put(path, json=clear, headers=headers).status_code, 503)
        self.assertEqual(alice.get('/api/games').json['games'][0]['copies'], [selected, empty])
        self.assertEqual(alice.put(path, json=clear, headers=headers).status_code, 200)
        self.assertEqual(alice.put(path, json=clear, headers=headers).headers['Idempotency-Replayed'], '1')
        self.assertEqual(alice.get('/api/games').json['games'][0]['copies'], [])
        with app.app_context():
            self.assertEqual(GameCopyAddon.query.count(), 0)

    def test_personal_playtime_validation_status_changes_and_privacy(self):
        alice, bob, _ = self.friend_accounts()
        data = {'title': 'Spielzeit', 'copies': [], 'playtime_minutes': 125}
        self.assertEqual(alice.post('/api/games', json=data).status_code, 400)
        data['status'] = 'Gespielt'
        for invalid in (-1, 60_000_000, True, 1.5, '125'):
            with self.subTest(value=invalid):
                self.assertEqual(alice.post('/api/games', json={**data, 'playtime_minutes': invalid}).status_code, 400)
        key = str(uuid4())
        for _ in range(2):
            self.assertEqual(alice.post('/api/games', json=data, headers={'Idempotency-Key': key}).status_code, 201)
        game, = alice.get('/api/games').json['games']
        path = f"/api/games/{game['id']}"
        self.assertEqual(game['playtime_minutes'], 125)
        self.assertEqual(alice.put(path, json={'version': 1, 'status': 'Abgebrochen', 'playtime_minutes': 0}).status_code, 400)
        self.assertEqual(alice.put(path, json={'version': 1, 'status': 'Abgebrochen'}).status_code, 200)
        self.assertEqual(alice.put(path, json={'version': 2, 'playtime_minutes': None}).status_code, 400)
        self.assertEqual(alice.put(path, json={'version': 2, 'status': 'Gespielt'}).status_code, 200)
        self.assertEqual(alice.get('/api/games').json['games'][0]['playtime_minutes'], 125)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 201)
        self.assertEqual(bob.put('/api/friends/2', json={}).status_code, 200)
        self.assertNotIn('playtime_minutes', bob.get('/api/friends/2/games').json['games'][0])
        self.assertEqual(alice.put(path, json={'version': 1, 'playtime_minutes': None}).status_code, 409)
        self.assertEqual(alice.put(path, json={'version': 3, 'playtime_minutes': None}).status_code, 200)
        self.assertIsNone(alice.get('/api/games').json['games'][0]['playtime_minutes'])

    @patch('files.igdb.get_igdb_credentials', return_value={'client_id': 'test', 'access_token': 'sample'})
    @patch('files.igdb.requests.post')
    def test_igdb_playtime_handles_partial_records_missing_data_and_outages(self, post, _credentials):
        from requests import Timeout

        path = '/api/igdb/playtime/1942'
        self.assertEqual(self.client.get(path).status_code, 401)
        self.register()
        post.return_value.json.return_value = [{'game_id': 1942, 'hastily': 3600, 'normally': 5020, 'completely': 0}]
        for _ in range(2):
            self.assertEqual(self.client.get(path).json, {'hastily': 3600, 'normally': 5020})
        post.assert_called_once()
        self.assertTrue(post.call_args.args[0].endswith('/game_time_to_beats'))
        self.assertIn('where game_id = 1942;', post.call_args.kwargs['data'])
        post.return_value.json.return_value = []
        self.assertEqual(self.client.get('/api/igdb/playtime/2').json, {})
        post.side_effect = Timeout('upstream')
        self.assertEqual(self.client.get('/api/igdb/playtime/3').status_code, 502)
        self.assertEqual(self.client.get('/api/igdb/playtime/0').status_code, 400)

    @patch.dict(app.config, APP_VERSION='0.60')
    @patch('files.igdb_genres.BATCH_SIZE', 1)
    @patch('files.igdb_genres.get_igdb_credentials', return_value={'client_id': 'test', 'access_token': 'sample'})
    @patch('files.igdb_genres.requests.post')
    def test_060_genre_backfill_resumes_across_sessions_and_preserves_versions(self, post, _credentials):
        from requests import Timeout
        from files.models import GameGenreRefresh

        path = '/api/games/genres/refresh'
        payload = {'backfill': True}
        self.assertEqual(self.client.post(path, json=payload).status_code, 401)
        self.assertEqual(self.admin_client().post(path, json=payload).status_code, 403)
        alice, bob, _ = self.friend_accounts()
        android = app.test_client()
        self.assertTrue(android.post('/api/session', json={'username': 'Alice', 'password': 'password1'}).json['authenticated'])
        with app.app_context():
            alice_id = User.query.filter_by(username='Alice').one().id
            bob_id = User.query.filter_by(username='Böb').one().id
            db.session.add_all([Game(user_id=owner, igdb_id=igdb_id, title=title, version=7, rating=9)
                                for owner, igdb_id, title in ((alice_id, 42, 'RPG'), (alice_id, 43, 'Kein Genre'),
                                                             (alice_id, None, 'Manuell'), (bob_id, 44, 'Fremd'))])
            db.session.add(GameGenreRefresh(user_id=alice_id, completed_060=True))
            db.session.commit()
        self.assertEqual(alice.post(path, json={**payload, 'id': 44}).status_code, 400)
        before = alice.get('/api/games').json
        self.assertTrue(before['genre_work']['backfill'])
        post.return_value.json.return_value = [
            {'id': 42, 'genres': [{'name': 'Role-playing (RPG)'}], 'themes': [{'name': 'Action'}, {'name': 'Fantasy'}]},
        ]
        self.assertEqual(alice.post(path, json=payload).json, {'state': 'more'})
        self.assertIn('where id = (42);', post.call_args.kwargs['data'])
        post.side_effect = Timeout('upstream')
        self.assertEqual(android.post(path, json=payload).json, {'state': 'unavailable'})
        self.assertEqual(alice.get('/api/games/genres').json, {
            'genres': {'42': ['Role-playing (RPG)']}, 'complete': False,
        })
        post.side_effect = None
        post.return_value.json.return_value = []
        self.assertEqual(android.post(path, json=payload).json, {'state': 'complete'})
        self.assertIn('where id = (43);', post.call_args.kwargs['data'])
        self.assertEqual(alice.post(path, json=payload).json, {'state': 'complete'})
        self.assertEqual(post.call_count, 3)
        result = alice.get('/api/games').json
        self.assertFalse(result['genre_work']['backfill'])
        expected = {42: {'genres': ['Role-playing (RPG)'], 'themes': ['Action', 'Fantasy']}, 43: {'genres': [], 'themes': []}}
        self.assertEqual(result['games'], [{**game, **expected.get(game['igdb_id'], {})} for game in before['games']])
        self.assertIsNone(bob.get('/api/games').json['games'][0]['genres'])
        with patch.dict(app.config, APP_VERSION='0.61'):
            self.assertEqual(bob.post(path, json=payload).json, {'state': 'complete'})
            self.assertFalse(bob.get('/api/games').json['genre_work']['backfill'])
        self.assertEqual(post.call_count, 3)

    @patch('files.igdb_genres.get_igdb_credentials', return_value={'client_id': 'test', 'access_token': 'sample'})
    @patch('files.igdb_genres.requests.post')
    def test_new_and_relinked_games_store_genres_after_060(self, post, _credentials):
        from requests import Timeout

        self.register()
        post.return_value.json.return_value = [{'id': 42, 'genres': [{'name': 'Shooter'}], 'themes': [{'name': 'Action'}]}]
        self.assertEqual(self.add_game(igdb_id=42).status_code, 201)
        game, = self.client.get('/api/games').json['games']
        self.assertEqual(game['genres'], ['Shooter'])
        self.assertEqual(game['themes'], ['Action'])
        path = f"/api/games/{game['id']}"
        self.assertEqual(self.client.put(path, json={'version': game['version'], 'genres': ['Action']}).status_code, 400)
        post.side_effect = Timeout('upstream')
        key = str(uuid4())
        data = {'version': game['version'], 'igdb_id': 43}
        self.assertEqual(self.client.put(path, json=data, headers={'Idempotency-Key': key}).status_code, 200)
        replay = self.client.put(path, json=data, headers={'Idempotency-Key': key})
        self.assertEqual(replay.headers['Idempotency-Replayed'], '1')
        self.assertEqual(post.call_count, 2)
        result = self.client.get('/api/games').json
        self.assertIsNone(result['games'][0]['genres'])
        self.assertTrue(result['genre_work']['pending'])
        post.side_effect = None
        post.return_value.json.return_value = [{'id': 43, 'genres': [{'name': 'Adventure'}]}]
        with patch.dict(app.config, APP_VERSION='0.61'):
            result = self.client.post('/api/games/genres/refresh', json={'backfill': False})
            self.assertEqual(result.json, {'state': 'complete'})
        self.assertIn('where id = (43);', post.call_args.kwargs['data'])
        game, = self.client.get('/api/games').json['games']
        self.assertEqual(game['genres'], ['Adventure'])
        self.assertEqual(self.client.put(path, json={'version': game['version'], 'igdb_id': None}).status_code, 200)
        self.assertIsNone(self.client.get('/api/games').json['games'][0]['genres'])
        self.assertIsNone(self.client.get('/api/games').json['games'][0]['themes'])

    @patch.dict(app.config, APP_VERSION='0.60')
    def test_genre_backfill_serializes_clients_and_ignores_a_replaced_link(self):
        self.register()
        android = app.test_client()
        self.assertTrue(android.post('/api/session', json={'username': 'Tester', 'password': 'password1'}).json['authenticated'])
        with app.app_context():
            db.session.add(Game(user_id=User.query.filter_by(username='Tester').one().id, title='Spiel', igdb_id=42))
            db.session.commit()
        game, = self.client.get('/api/games').json['games']
        started = Event()
        resume = Event()

        def lookup(ids):
            if ids == [42]:
                started.set()
                self.assertTrue(resume.wait(5))
                return {42: {'genres': ['Shooter'], 'themes': ['Action']}}
            return {43: {'genres': ['Adventure'], 'themes': ['Fantasy']}}

        path = '/api/games/genres/refresh'
        payload = {'backfill': True}
        with patch('files.igdb_genres.lookup_genres_and_themes', side_effect=lookup) as fetch, ThreadPoolExecutor(1) as pool:
            first = pool.submit(self.client.post, path, json=payload)
            try:
                self.assertTrue(started.wait(5))
                self.assertEqual(android.post(path, json=payload).json, {'state': 'running'})
                changed = android.put(f"/api/games/{game['id']}", json={'version': game['version'], 'igdb_id': 43})
                self.assertEqual(changed.status_code, 200)
            finally:
                resume.set()
            self.assertEqual(first.result(timeout=5).json, {'state': 'complete'})
            self.assertEqual(fetch.call_count, 2)
        final, = self.client.get('/api/games').json['games']
        self.assertEqual((final['igdb_id'], final['genres'], final['version']), (43, ['Adventure'], game['version'] + 1))
        self.assertEqual(final['themes'], ['Fantasy'])

    @patch.dict(app.config, APP_VERSION='0.60')
    def test_theme_migration_corrects_old_genres_and_reopens_completed_060_account(self):
        from files.migrations import migrate_game_genres
        from files.models import GameGenreRefresh

        self.register()
        with app.app_context():
            user_id = User.query.filter_by(username='Tester').one().id
            game = Game(user_id=user_id, title='Spiel', igdb_id=42, genres=['Action', 'Shooter'], rating=8)
            db.session.add_all([game, GameGenreRefresh(user_id=user_id, completed_060=True)])
            db.session.commit()
            before = game.to_dict()
            db.session.remove()
            with db.engine.begin() as connection:
                connection.exec_driver_sql('ALTER TABLE game DROP COLUMN themes')
                connection.exec_driver_sql('ALTER TABLE game_genre_refresh DROP COLUMN themes_completed_060')
            migrate_game_genres()
            migrate_game_genres()
        result = self.client.get('/api/games').json
        self.assertEqual(result['games'], [{**before, 'genres': ['Shooter']}])
        self.assertTrue(result['genre_work']['backfill'])
        with patch('files.igdb_genres.lookup_genres_and_themes', return_value={42: {'genres': ['Adventure'], 'themes': ['Action']}}) as fetch:
            for _ in range(2):
                self.assertEqual(self.client.post('/api/games/genres/refresh', json={'backfill': True}).json['state'], 'complete')
            fetch.assert_called_once_with([42])
        self.assertEqual(self.client.get('/api/games').json['games'], [{**before, 'genres': ['Shooter'], 'themes': ['Action']}])

    def test_retired_admin_playtime_import_preserves_saved_durations(self):
        from files.models import IgdbPlaytime, SchemaMigration

        admin = self.admin_client()
        self.assertNotIn(b'adminPlaytimeBtn', admin.get('/admin').data)
        self.assertEqual(admin.post('/api/admin/igdb-playtime/import').status_code, 404)
        player, _, _ = self.friend_accounts()
        for igdb_id, durations in ((1942, {'hastily': 133200}), (3, {})):
            self.assertEqual(player.post('/api/games', json={
                'title': f'Bestand {igdb_id}', 'igdb_id': igdb_id, 'copies': [],
            }).status_code, 201)
            with app.app_context():
                db.session.add(IgdbPlaytime(igdb_id=igdb_id, durations=durations))
                db.session.commit()
        with app.app_context():
            db.session.add(SchemaMigration(name='2026_11_igdb_playtime_import'))
            db.session.commit()
        with patch('files.igdb_playtime.fetch_game_durations') as fetch:
            games = player.get('/api/games').json['games']
            self.assertEqual({game['igdb_id']: game['igdb_playtime'] for game in games},
                             {1942: {'hastily': 133200}, 3: {}})
            self.assertEqual(player.get('/api/igdb/playtime/3').json, {})
            fetch.assert_not_called()

    def test_igdb_playtime_table_is_added_to_existing_database_on_startup(self):
        from files.app import create_app
        from files.migrations import COPIES_MIGRATION
        from files.models import IgdbPlaytime, SchemaMigration

        self.register()
        self.assertEqual(self.add_game().status_code, 201)
        old_games = self.client.get('/api/games').json['games']
        with app.app_context():
            db.session.add(SchemaMigration(name=COPIES_MIGRATION))
            db.session.commit()
            IgdbPlaytime.__table__.drop(db.engine)
        with patch('files.igdb.requests.post') as post:
            restarted = create_app()
            post.assert_not_called()
        with restarted.app_context():
            try:
                self.assertEqual(IgdbPlaytime.query.count(), 0)
                self.assertEqual([game.to_dict() for game in Game.query.all()], old_games)
            finally:
                db.session.remove()
                db.engine.dispose()

    def test_playtime_column_migration_preserves_games_versions_and_copies(self):
        from files.migrations import migrate_game_playtime

        self.register()
        self.assertEqual(self.add_game().status_code, 201)
        old, = self.client.get('/api/games').json['games']
        with app.app_context():
            with db.engine.begin() as connection:
                connection.exec_driver_sql('ALTER TABLE game DROP COLUMN playtime_minutes')
            migrate_game_playtime()
            migrate_game_playtime()
            with db.engine.connect() as connection:
                self.assertEqual(connection.exec_driver_sql('PRAGMA integrity_check').scalar(), 'ok')
                self.assertEqual(connection.exec_driver_sql('PRAGMA foreign_key_check').fetchall(), [])
        self.assertEqual(self.client.get('/api/games').json['games'], [old])

    @patch('files.routes.wishlist.catalog')
    @patch('files.routes.wishlist.today')
    def test_wishlist_release_precision_isolation_and_delivery(self, today, catalog):
        from datetime import date
        from requests import Timeout
        path = '/api/wishlist'
        alice, bob, _ = self.friend_accounts()
        day = date(2026, 11, 20)
        today.return_value = day
        release = dict(platform=dict(id=6, name='PC'), release_region=dict(region='europe'),
                       date_format=dict(format='YYYY'), y=2026, m=11, date=1795219200)
        game = dict(id=42, name='Nordlicht', release_dates=[release])
        catalog.return_value = {42: game}
        selected = dict(platform=6, region='europe')
        self.assertEqual(alice.get(path + '/42/options').json['options'][0]['day'], None)
        self.assertEqual(alice.put(path + '/42', json={**selected, 'user_id': 2}).status_code, 400)
        for _ in range(2):
            self.assertEqual(alice.put(path + '/42', json=selected).status_code, 200)
        self.assertEqual(bob.get(path).json['items'], [])
        self.assertFalse(alice.get(path).json['items'][0]['notify'])
        release['date_format']['format'] = 'YYYYMMDD'
        release['date'] = 1795219200 + 86400
        self.assertFalse(alice.get(path).json['items'][0]['notify'])
        today.return_value = date(2026, 11, 23)
        catalog.side_effect = Timeout()
        self.assertFalse(alice.get(path).json['items'][0]['notify'])
        catalog.side_effect = None
        self.assertTrue(alice.get(path).json['items'][0]['notify'])
        alice.post(path + '/42/seen', json={'client': 'web'})
        self.assertFalse(alice.get(path).json['items'][0]['notify'])
        self.assertTrue(alice.get(path + '?client=android').json['items'][0]['notify'])
        bob.delete(path + '/42')
        self.assertEqual(len(alice.get(path).json['items']), 1)
        alice.delete(path + '/42')
        self.assertEqual(alice.get(path).json['items'], [])

    def test_game_defaults_isolation_validation_and_csrf(self):
        path = '/api/account/game-defaults'
        self.assertEqual(self.client.get(path).status_code, 401)
        self.assertEqual(self.client.put(path, json={}).status_code, 401)
        alice, bob, _ = self.friend_accounts()
        original = alice.get(path).json
        values = dict(game_type=0, format='Physisch', status='Gespielt', platforms=['Steam', 'Switch'])
        self.assertEqual(alice.put(path, json=values).json, values)
        self.assertEqual(alice.get('/api/session').json['user']['game_defaults'], values)
        self.assertEqual(bob.get(path).json, original)
        self.assertEqual(alice.get(path).headers['Cache-Control'], 'no-store')
        for field, invalid in [('game_type', True), ('game_type', '0'), ('game_type', 15),
                               ('format', []), ('status', 'Fertig'), ('platforms', ['Unknown']),
                               ('platforms', 'Steam'), ('platforms', [None])]:
            self.assertEqual(alice.put(path, json={**values, field: invalid}).status_code, 400)
        for invalid in ({}, [], {**values, 'user_id': 2}):
            self.assertEqual(alice.put(path, json=invalid).status_code, 400)
        self.assertEqual(alice.get(path).json, values)
        self.assertEqual(alice.put(path, json=original).json, original)
        app.config['WTF_CSRF_ENABLED'] = True
        self.assertEqual(alice.put(path, json=values).status_code, 400)
        token = alice.get('/api/session').json['csrf_token']
        self.assertEqual(alice.put(path, json=values, headers={'X-CSRFToken': token}).status_code, 200)

    def test_game_defaults_additive_schema_preserves_data_and_cascades(self):
        from files.models import UserGameDefaults
        self.register()
        self.add_game()
        before = self.client.get('/api/games').json
        with app.app_context():
            UserGameDefaults.__table__.drop(db.engine)
            db.create_all()
            self.assertEqual(User.query.count(), 2)
        self.assertEqual(self.client.get('/api/games').json, before)
        values = dict(game_type=None, format='Physisch', status='Abgebrochen', platforms=[])
        self.assertEqual(self.client.put('/api/account/game-defaults', json=values).status_code, 200)
        self.assertEqual(self.client.get('/api/games').json, before)
        self.assertIn('Standardwerte für neue Spiele', self.client.get('/').text)
        self.assertEqual(self.client.delete('/api/account', json={'current_password': 'password1'}).status_code, 200)
        with app.app_context():
            self.assertEqual(UserGameDefaults.query.count(), 0)

    def test_game_defaults_failed_write_rolls_back(self):
        self.register()
        values = dict(game_type=1, format='Physisch', status='Gespielt', platforms=['Steam'])
        with patch.object(db.session, 'commit', side_effect=SQLAlchemyError('simulated')):
            self.assertEqual(self.client.put('/api/account/game-defaults', json=values).status_code, 503)
        self.assertEqual(self.client.get('/api/account/game-defaults').json['format'], 'Digital')

    def test_admin_panel_counts_and_separates_collection_permissions(self):
        from datetime import date
        from files.models import Friendship, Wish

        self.assertEqual(self.client.get('/admin').location, '/login')
        path = '/api/admin/overview'
        self.assertEqual(self.client.get(path).status_code, 401)
        admin = self.admin_client()
        self.assertEqual(admin.get('/').location, '/admin')
        panel = admin.get('/admin')
        self.assertEqual(panel.status_code, 200)
        self.assertEqual(panel.headers['Cache-Control'], 'no-store')
        self.assertNotIn('id="gameModal"', panel.text)
        self.assertIn('data-admin-view="sicherheit"', panel.text)
        self.assertTrue(admin.get('/api/session').json['capabilities']['admin_control_panel'])
        self.assertEqual(admin.get(path).json, dict(accounts=0, games=0, copies=0,
                                                    digital=0, physical=0, wishes=0))
        self.assertEqual(admin.get('/api/users').json, [])
        self.assertEqual(admin.delete('/api/account', json={'current_password': 'password1'}).status_code, 409)

        alice, bob, _ = self.friend_accounts()
        self.assertEqual(alice.get('/admin').status_code, 403)
        self.assertEqual(alice.get(path).status_code, 403)
        self.assertEqual(alice.get('/api/users').status_code, 403)
        for client, copies in (
            (alice, [{'platform': 'Steam', 'format': 'Digital', 'edition': ''},
                     {'platform': 'Switch', 'format': 'Physisch', 'edition': ''}]),
            (bob, []),
        ):
            saved = client.post('/api/games', json={
                'title': 'Gemeinsamer Titel', 'igdb_id': 123, 'copies': copies,
            })
            self.assertEqual(saved.status_code, 201, saved.json)
        with app.app_context():
            db.session.add(User(username='Reserve', username_key='reserve', password=ADMIN_PASSWORD_HASH, is_admin=True))
            db.session.add(Game(user_id=1, title='Alter Admin-Titel', igdb_id=123))
            db.session.add(Friendship(user_low=1, user_high=2, requested_by=1, status='accepted'))
            for user_id in (1, 2):
                db.session.add(Wish(user_id=user_id, game_id=123, platform=6, region='DE', snapshot={},
                                    created=date(2026, 12, 6), web_seen=False, android_seen=False))
            db.session.commit()

        overview = admin.get(path)
        self.assertEqual(overview.headers['Cache-Control'], 'no-store')
        self.assertEqual(overview.json, dict(accounts=3, games=2, copies=2, digital=1, physical=1, wishes=1))
        users = admin.get('/api/users').json
        self.assertEqual({user['username']: user['games'] for user in users},
                         {'Alice': 1, 'Böb': 1, 'Charlie': 0})
        self.assertEqual(alice.get('/api/friends').json, {'friends': []})
        self.assertEqual(alice.post('/api/friends', json={'username': 'Admin'}).status_code, 404)
        self.assertEqual(alice.get('/api/friends/1/games').status_code, 403)
        self.assertEqual(alice.put('/api/friends/1', json={}).status_code, 404)
        for method, url in (
            ('GET', '/api/games'), ('POST', '/api/games'), ('PUT', '/api/games/1'), ('DELETE', '/api/games/1'),
            ('GET', '/api/games/1/cover/snapshot'), ('GET', '/api/discover'), ('POST', '/api/search'),
            ('GET', '/api/igdb/playtime/123'), ('POST', '/api/igdb-token'), ('GET', '/api/friends'),
            ('GET', '/api/account/game-defaults'), ('GET', '/api/wishlist'), ('PUT', '/api/wishlist/123'),
            ('GET', '/steam'), ('POST', '/steam/connect'), ('POST', '/api/steam/import'),
            ('POST', '/api/playstation/import'), ('POST', '/api/playstation/trophies/refresh'),
        ):
            with self.subTest(method=method, url=url):
                self.assertEqual(admin.open(url, method=method).status_code, 403)
        self.assertEqual(admin.delete('/api/users/1').status_code, 403)
        self.assertFalse(alice.get('/api/session').json['user']['is_admin'])

    def test_terminal_admin_reset_and_password_change_require_correct_credentials(self):
        import re
        from click.testing import CliRunner
        from files.reset_admin_password import main

        self.register()
        self.add_game()
        before = self.client.get('/api/games').json
        reset = CliRunner().invoke(main)
        temporary_password = reset.stdout.strip()
        self.assertEqual(reset.exit_code, 0)
        self.assertEqual(reset.stderr, '')
        self.assertTrue(re.fullmatch(r'[A-Za-z0-9_-]{43}\n', reset.stdout))
        self.assertEqual(self.client.get('/api/games').json, before)

        anonymous = app.test_client()
        self.assertEqual(anonymous.post('/api/session', json={'username': 'Admin', 'password': 'password1'}).status_code, 401)
        app.config['WTF_CSRF_ENABLED'] = True
        signed_in = anonymous.post('/api/session', json={'username': 'Admin', 'password': temporary_password},
                                   headers={'X-CSRFToken': anonymous.get('/api/session').json['csrf_token']})
        self.assertEqual(signed_in.status_code, 200)
        headers = {'X-CSRFToken': signed_in.json['csrf_token']}
        change = dict(username='Admin', current_password=temporary_password,
                      new_password='new-password1', new_password_confirm='new-password1')
        self.assertEqual(anonymous.put('/api/account', json=change).status_code, 400)
        self.assertEqual(anonymous.put('/api/account', headers=headers,
                                       json={**change, 'current_password': 'password1'}).status_code, 403)
        self.assertEqual(anonymous.put('/api/account', headers=headers,
                                       json={**change, 'new_password_confirm': 'mismatch'}).status_code, 400)
        self.assertEqual(anonymous.put('/api/account', headers=headers, json=change).status_code, 200)
        for password, status in ((temporary_password, 401), ('new-password1', 200)):
            client = app.test_client()
            token = client.get('/api/session').json['csrf_token']
            login = client.post('/api/session', headers={'X-CSRFToken': token},
                                json={'username': 'Admin', 'password': password})
            self.assertEqual(login.status_code, status)
        regular = app.test_client()
        token = regular.get('/api/session').json['csrf_token']
        self.assertEqual(regular.post('/api/session', headers={'X-CSRFToken': token},
                                      json={'username': 'Tester', 'password': 'password1'}).status_code, 200)
        self.assertEqual(regular.get('/api/games').json, before)

    def test_terminal_reset_requires_admin_target_and_existing_writable_database(self):
        from pathlib import Path
        from click.testing import CliRunner
        from werkzeug.security import check_password_hash
        from files.reset_admin_password import main

        self.register()
        with app.app_context():
            db.session.add(User(username='Reserve', username_key='reserve', password=ADMIN_PASSWORD_HASH, is_admin=True))
            db.session.commit()
        runner = CliRunner()
        for args in ([], ['Tester'], ['Fehlt']):
            result = runner.invoke(main, args)
            self.assertEqual(result.exit_code, 1)
            self.assertEqual(result.stdout, '')
            self.assertTrue(result.stderr)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'nicht-vorhanden.db'
            missing = runner.invoke(main, ['Admin'], env={'DATABASE_PATH': str(path)})
            self.assertEqual(missing.exit_code, 1)
            self.assertEqual(missing.stdout, '')
            self.assertFalse(path.exists())

        with app.app_context(), db.engine.begin() as connection:
            connection.exec_driver_sql("""
                CREATE TRIGGER reject_admin_password BEFORE UPDATE OF password ON user
                BEGIN SELECT RAISE(ABORT, 'simulated failure'); END
            """)
        failed = runner.invoke(main, ['Reserve'])
        self.assertEqual(failed.exit_code, 1)
        self.assertEqual(failed.stdout, '')
        with app.app_context(), db.engine.begin() as connection:
            connection.exec_driver_sql('DROP TRIGGER reject_admin_password')
        with app.app_context():
            self.assertEqual(db.session.get(User, 1).password, ADMIN_PASSWORD_HASH)
            self.assertEqual(User.query.filter_by(username='Reserve').one().password, ADMIN_PASSWORD_HASH)

        targeted = runner.invoke(main, [' rEsErVe '])
        self.assertEqual(targeted.exit_code, 0)
        with app.app_context():
            self.assertEqual(db.session.get(User, 1).password, ADMIN_PASSWORD_HASH)
            self.assertTrue(check_password_hash(User.query.filter_by(username='Reserve').one().password,
                                                targeted.stdout.strip()))

    def test_terminal_reset_cannot_be_overwritten_using_prior_admin_password(self):
        from click.testing import CliRunner
        from files.reset_admin_password import main

        admin = self.admin_client()
        reset_password = []

        def generate_after_terminal_reset(password):
            reset = CliRunner().invoke(main)
            self.assertEqual(reset.exit_code, 0)
            reset_password.append(reset.stdout.strip())
            return generate_password_hash(password)

        with patch('files.routes.users.generate_password_hash', side_effect=generate_after_terminal_reset):
            response = admin.put('/api/account', json=dict(username='Admin', current_password='password1',
                                 new_password='other-password', new_password_confirm='other-password'))
        self.assertEqual(response.status_code, 409)
        login = app.test_client().post('/api/session', json={'username': 'Admin', 'password': reset_password[0]})
        self.assertEqual(login.status_code, 200)

    def test_concurrent_admin_self_deletions_protect_last_admin(self):
        with app.app_context():
            db.session.add(User(username='Reserve', username_key='reserve', password=ADMIN_PASSWORD_HASH, is_admin=True))
            db.session.commit()
        barrier = Barrier(2)

        def delete_own_account(username):
            client = app.test_client()
            self.assertEqual(client.post('/login', data={'username': username, 'password': 'password1'}).status_code, 302)
            barrier.wait(timeout=10)
            return client.delete('/api/account', json={'current_password': 'password1'}).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(delete_own_account, ['Admin', 'Reserve'])), [200, 409])
        with app.app_context():
            self.assertEqual(User.query.filter_by(is_admin=True).count(), 1)

    def test_admin_collection_migration_is_atomic_and_preserves_every_other_record(self):
        from datetime import date
        from files.app import create_app
        from files.migrations import ADMIN_COLLECTION_MIGRATION, migrate_admin_collection, migrate_game_copies
        from files.models import (Friendship, GameAddon, GameCover, GameCopy, IgdbPlaytime,
                                  PlayStationGame, SteamGame, UserAvatar, UserGameDefaults, Wish)

        self.register('Alice')
        self.register('Bob')
        with app.app_context():
            migrate_game_copies()
            db.session.add(User(username='Reserve', username_key='reserve', password=ADMIN_PASSWORD_HASH, is_admin=True))
            db.session.commit()
            for user in User.query.order_by(User.id):
                game = Game(user_id=user.id, title=f'Bestand von {user.username}', igdb_id=123,
                            status='Gespielt', rating=8, version=3, playtime_minutes=321)
                db.session.add(game)
                db.session.flush()
                db.session.add_all([
                    GameCopy(game_id=game.id, platform='Steam', format='Digital', edition='Deluxe'),
                    GamePlatformOwnership(game_id=game.id, platform='Steam'),
                    GameAddon(game_id=game.id, addon_id=456),
                    GameCover(game_id=game.id, data=b'cover-' + bytes([user.id]), digest='e' * 64),
                    SteamGame(user_id=user.id, game_id=game.id, app_id=5 + user.id),
                    PlayStationGame(game_id=game.id, account=str(user.id), sources=[], platforms={}),
                    UserAvatar(user_id=user.id, preset='mondritter'),
                    UserGameDefaults(user_id=user.id, values={'format': 'Digital'}),
                    GameWriteReceipt(user_id=user.id, key=str(uuid4()), fingerprint='e' * 64,
                                     response_body='{}', response_status=201),
                    Wish(user_id=user.id, game_id=123, platform=6, region='DE', snapshot={},
                         created=date(2026, 12, 6), web_seen=True, android_seen=False),
                ])
            db.session.add_all([
                IgdbPlaytime(igdb_id=123, durations={'hastily': 600}),
                Friendship(user_low=1, user_high=2, requested_by=1, status='accepted'),
                Friendship(user_low=2, user_high=3, requested_by=3, status='accepted'),
            ])
            db.session.commit()
            admin_game_id = db.session.scalar(db.select(Game.id).where(Game.user_id == 1))

        def snapshot():
            with db.engine.connect() as connection:
                self.assertEqual(connection.exec_driver_sql('PRAGMA foreign_key_check').fetchall(), [])
                self.assertEqual(connection.exec_driver_sql('PRAGMA integrity_check').scalar(), 'ok')
                return {
                    table.name: [dict(row) for row in connection.execute(
                        db.select(table).order_by(*table.primary_key.columns)
                    ).mappings()]
                    for table in db.metadata.sorted_tables
                }

        with app.app_context():
            before = snapshot()
            with db.engine.begin() as connection:
                connection.exec_driver_sql('''
                    CREATE TRIGGER admin_cleanup_failure BEFORE DELETE ON game
                    BEGIN SELECT RAISE(ABORT, 'simulated failure'); END
                ''')
            with self.assertRaises(SQLAlchemyError):
                migrate_admin_collection()
            self.assertEqual(snapshot(), before)
            with db.engine.begin() as connection:
                connection.exec_driver_sql('DROP TRIGGER admin_cleanup_failure')

        restarted = create_app()
        with restarted.app_context():
            try:
                before['game'] = [row for row in before['game'] if row['id'] != admin_game_id]
                for table in (GameCopy, GamePlatformOwnership, GameAddon, GameCover, SteamGame, PlayStationGame):
                    name = table.__tablename__
                    before[name] = [row for row in before[name] if row['game_id'] != admin_game_id]
                before['schema_migration'] += [{'name': ADMIN_COLLECTION_MIGRATION}]
                before['schema_migration'].sort(key=lambda row: row['name'])
                self.assertEqual(snapshot(), before)
                migrate_admin_collection()
                self.assertEqual(snapshot(), before)
            finally:
                db.engine.dispose()

    def test_imprint_publication_validates_contacts_and_is_independent_of_privacy(self):
        admin = self.admin_client()
        self.register()
        player = self.client
        visitor = app.test_client()
        settings = '/api/admin/imprint'
        contact = {'enabled': True, 'first_name': ' Ada ', 'last_name': 'Lovelace',
                   'address': '<Beispielstraße> 1\r\n12345 Beispielstadt', 'email': '', 'phone': '+49 30 123456'}
        app.config['WTF_CSRF_ENABLED'] = True
        admin_headers = {'X-CSRFToken': admin.get('/api/session').json['csrf_token']}
        player_headers = {'X-CSRFToken': player.get('/api/session').json['csrf_token']}

        self.assertEqual(visitor.get(settings).status_code, 401)
        self.assertEqual(player.get(settings).status_code, 403)
        self.assertEqual(player.put(settings, json=contact, headers=player_headers).status_code, 403)
        self.assertEqual(admin.put(settings, json=contact).status_code, 400)
        self.assertFalse(admin.get(settings).json['enabled'])
        self.assertEqual(visitor.get('/impressum').status_code, 404)
        self.assertNotIn(b'href="/impressum"', visitor.get('/login').data)
        for changes in ({'first_name': ' '}, {'last_name': ''}, {'address': ''}, {'phone': ''},
                        {'email': 'unvollständig'}, {'phone': 'abc'}, {'phone': None}, {'enabled': 1},
                        {'unexpected': True}):
            with self.subTest(changes=changes):
                response = admin.put(settings, json={**contact, **changes}, headers=admin_headers)
                self.assertEqual(response.status_code, 400)

        saved = admin.put(settings, json=contact, headers=admin_headers).json
        self.assertEqual(saved, {**contact, 'first_name': 'Ada', 'address': contact['address'].replace('\r\n', '\n')})
        self.assertEqual(admin.get(settings).json, saved)
        public = visitor.get('/impressum')
        self.assertEqual(public.status_code, 200)
        self.assertEqual(public.headers['Cache-Control'], 'no-store')
        self.assertIn('Ada Lovelace', public.text)
        self.assertIn('&lt;Beispielstraße&gt; 1\n12345 Beispielstadt', public.text)
        self.assertIn(saved['phone'], public.text)
        self.assertNotIn('E-Mail-Adresse', public.text)
        session = visitor.get('/api/session')
        self.assertTrue(session.json['imprint_enabled'])
        self.assertFalse(session.json['privacy_enabled'])
        self.assertNotIn(saved['phone'], session.text)
        self.assertIn(b'href="/impressum"', visitor.get('/login').data)
        self.assertNotIn(b'href="/datenschutz"', visitor.get('/login').data)
        self.assertNotIn(b'authPrivacyAccepted', visitor.get('/register').data)

        privacy = {'enabled': True, 'markdown': '# Datenschutzerklärung'}
        self.assertEqual(admin.put('/api/admin/privacy', json=privacy, headers=admin_headers).status_code, 200)
        for path in ('/login', '/register'):
            page = visitor.get(path).text
            self.assertLess(page.index('href="/datenschutz"'), page.index('href="/impressum"'))
        email_only = {**saved, 'email': 'ada@example.org', 'phone': ''}
        self.assertEqual(admin.put(settings, json=email_only, headers=admin_headers).json, email_only)
        self.assertIn('ada@example.org', visitor.get('/impressum').text)
        self.assertNotIn('Telefonnummer', visitor.get('/impressum').text)

        draft = {**email_only, 'enabled': False}
        self.assertEqual(admin.put(settings, json=draft, headers=admin_headers).json, draft)
        self.assertEqual(admin.get(settings).json, draft)
        self.assertEqual(visitor.get('/impressum').status_code, 404)
        self.assertEqual(visitor.get('/datenschutz').status_code, 200)
        session = visitor.get('/api/session').json
        self.assertFalse(session['imprint_enabled'])
        self.assertTrue(session['privacy_enabled'])
        self.assertNotIn(b'href="/impressum"', visitor.get('/login').data)

    def test_privacy_policy_publication_requires_admin_and_csrf_and_preserves_draft(self):
        admin = self.admin_client()
        self.register()
        player = self.client
        visitor = app.test_client()
        settings = '/api/admin/privacy'
        policy = {'enabled': True, 'markdown': '# Datenschutz\n\n<script>alert(1)</script>'}
        app.config['WTF_CSRF_ENABLED'] = True
        admin_headers = {'X-CSRFToken': admin.get('/api/session').json['csrf_token']}
        player_headers = {'X-CSRFToken': player.get('/api/session').json['csrf_token']}

        self.assertEqual(visitor.get(settings).status_code, 401)
        self.assertEqual(player.get(settings).status_code, 403)
        self.assertEqual(player.put(settings, json=policy, headers=player_headers).status_code, 403)
        self.assertEqual(admin.put(settings, json=policy).status_code, 400)
        self.assertEqual(admin.get(settings).json, {'enabled': False, 'markdown': ''})
        self.assertNotIn(b'href="/datenschutz"', visitor.get('/login').data)
        self.assertEqual(visitor.get('/datenschutz').status_code, 404)
        for invalid in (
            {'enabled': True, 'markdown': '   '},
            {'enabled': 1, 'markdown': 'Text'},
            {'enabled': False, 'markdown': 'x' * 50_001},
            {**policy, 'extra': True},
        ):
            self.assertEqual(admin.put(settings, json=invalid, headers=admin_headers).status_code, 400)

        self.assertEqual(admin.put(settings, json=policy, headers=admin_headers).json, policy)
        self.assertIn(b'data-admin-nav="datenschutz"', admin.get('/admin').data)
        for path in ('/login', '/register'):
            self.assertIn(b'href="/datenschutz"', visitor.get(path).data)
        public = visitor.get('/datenschutz')
        self.assertEqual(public.status_code, 200)
        self.assertEqual(public.headers['Cache-Control'], 'no-store')
        self.assertIn(b'<h1>Datenschutz</h1>', public.data)
        self.assertIn(b'&lt;script&gt;', public.data)
        self.assertNotIn(b'<script>', public.data)
        self.assertTrue(visitor.get('/api/session').json['privacy_enabled'])

        draft = {**policy, 'enabled': False}
        self.assertEqual(admin.put(settings, json=draft, headers=admin_headers).json, draft)
        self.assertEqual(admin.get(settings).json, draft)
        self.assertFalse(visitor.get('/api/session').json['privacy_enabled'])
        self.assertEqual(visitor.get('/datenschutz').status_code, 404)
        self.assertNotIn(b'href="/datenschutz"', visitor.get('/login').data)

    def test_admin_backup_permissions_and_csrf(self):
        self.assertEqual(self.client.post('/api/admin/backup').status_code, 401)
        self.register('Other')
        self.assertEqual(self.client.post('/api/admin/backup').status_code, 403)
        self.assertNotIn('id="adminModal"', self.client.get('/').text)
        admin = self.admin_client()
        self.assertIn('Serververwaltung', admin.get('/admin').text)
        app.config['WTF_CSRF_ENABLED'] = True
        self.assertEqual(admin.post('/api/admin/backup').status_code, 400)
        token = admin.get('/api/csrf-token').json['csrf_token']
        response = admin.post('/api/admin/backup', headers={'X-CSRFToken': token})
        self.assertEqual(response.status_code, 200)
        response.close()

    def test_admin_backup_is_complete_standalone_snapshot(self):
        import sqlite3
        self.register()
        self.add_game()
        with app.app_context():
            raw = db.engine.raw_connection()
            try:
                before = list(raw.driver_connection.iterdump())
            finally:
                raw.close()
        response = self.admin_client().post('/api/admin/backup')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Cache-Control'], 'no-store')
        self.assertIn('attachment;', response.headers['Content-Disposition'])
        self.assertIn('.db', response.headers['Content-Disposition'])
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, 'restored.db')
            with open(path, 'wb') as backup:
                backup.write(response.data)
            with sqlite3.connect(path) as restored:
                self.assertEqual(restored.execute('PRAGMA integrity_check').fetchone()[0], 'ok')
                self.assertEqual(restored.execute('PRAGMA foreign_key_check').fetchall(), [])
                self.assertEqual(list(restored.iterdump()), before)
        response.close()
        self.add_game(title='Nach Backup', igdb_id=456)
        self.assertEqual(len(self.client.get('/api/games').json['games']), 2)

    def test_admin_backup_failure_is_readable(self):
        admin = self.admin_client()
        with patch('files.routes.admin.tempfile.TemporaryDirectory', side_effect=OSError('disk full')):
            response = admin.post('/api/admin/backup')
        self.assertEqual(response.status_code, 503)
        self.assertIn('Backup konnte nicht erstellt', response.json['error'])
        self.assertEqual(response.headers['Cache-Control'], 'no-store')

    def test_friendship_requires_mutual_consent_and_revokes_access(self):
        alice, bob, charlie = self.friend_accounts()
        bob.post('/api/games', json={'title': 'Private Bibliothek', 'rating': 0,
            'owned_platform': 'Steam', 'format': 'Digital', 'status': 'Gespielt'}).json
        self.assertEqual(alice.get('/api/friends/3/games').status_code, 403)
        self.assertEqual(alice.post('/api/friends', json={'username': ' BÖB '}).status_code, 201)
        self.assertEqual(alice.get('/api/friends/3/games').status_code, 403)
        self.assertEqual(bob.get('/api/friends/2/games').status_code, 403)
        self.assertFalse(alice.get('/api/friends').json['friends'][0]['incoming'])
        incoming = bob.get('/api/friends').json['friends'][0]
        self.assertEqual(incoming, {'id': 2, 'username': 'Alice', 'status': 'pending', 'incoming': True})
        self.assertEqual(alice.put('/api/friends/3', json={}).status_code, 403)
        self.assertEqual(charlie.put('/api/friends/2', json={}).status_code, 404)
        self.assertEqual(bob.put('/api/friends/2', json={}).status_code, 200)
        shared = alice.get('/api/friends/3/games')
        self.assertEqual(shared.status_code, 200)
        self.assertEqual(shared.headers['Cache-Control'], 'no-store')
        self.assertEqual(shared.json['user'], {'id': 3, 'username': 'Böb'})
        self.assertEqual(shared.json['games'][0]['title'], 'Private Bibliothek')
        self.assertEqual(shared.json['games'][0]['owned_platform'], 'Steam')
        self.assertEqual(shared.json['games'][0]['rating'], 0)
        self.assertEqual(bob.get('/api/friends/2/games').json['games'], [])
        self.assertEqual(alice.get('/api/games').json['games'], [])
        self.assertEqual(charlie.get('/api/friends/3/games').status_code, 403)
        game_id = shared.json['games'][0]['id']
        self.assertEqual(alice.put(f'/api/games/{game_id}', json={'title': 'Hacked', 'version': 1}).status_code, 403)
        self.assertEqual(alice.delete(f'/api/games/{game_id}').status_code, 403)
        self.assertEqual(alice.delete('/api/friends/3', json={}).status_code, 200)
        self.assertEqual(alice.get('/api/friends/3/games').status_code, 403)
        self.assertEqual(bob.get('/api/friends/2/games').status_code, 403)
        self.assertEqual(bob.get('/api/games').json['games'][0]['title'], 'Private Bibliothek')

    def test_custom_cover_lifecycle_and_access(self):
        alice, bob, charlie = self.friend_accounts()
        app.config['WTF_CSRF_ENABLED'] = True

        def csrf(client):
            return {'X-CSRFToken': client.get('/api/session').json['csrf_token']}

        def image(color):
            buffer = BytesIO()
            Image.new('RGB', (64, 96), color).save(buffer, 'JPEG')
            return b64encode(buffer.getvalue()).decode('ascii')

        igdb_cover = 'https://images.igdb.com/igdb/image/upload/test.jpg'
        payload = {'title': 'Spiel', 'owned_platform': 'Steam', 'cover_url': igdb_cover, 'custom_cover': image('red')}
        self.assertEqual(alice.post('/api/games', json=payload).status_code, 400)
        headers = {**csrf(alice), 'Idempotency-Key': str(uuid4())}
        self.assertEqual(alice.post('/api/games', json=payload, headers=headers).status_code, 201)
        replay = alice.post('/api/games', json=payload, headers=headers)
        self.assertEqual(replay.headers['Idempotency-Replayed'], '1')
        game, = alice.get('/api/games').json['games']
        self.assertEqual(game['cover_url'], igdb_cover)
        cover = game['custom_cover_url']
        statements = []

        def capture_queries(_connection, _cursor, statement, *_args):
            statements.append(statement)

        with app.app_context():
            engine = db.engine
        event.listen(engine, 'before_cursor_execute', capture_queries)
        try:
            self.assertTrue(alice.get('/api/session').json['authenticated'])
            self.assertFalse(any('game' in statement.lower() and 'user_game_defaults' not in statement.lower()
                                 for statement in statements), statements)
            statements.clear()
            response = alice.get(cover)
            self.assertFalse(any('game_copy' in statement or 'igdb_addon_catalog' in statement
                                 or 'play_station_game' in statement for statement in statements), statements)
        finally:
            event.remove(engine, 'before_cursor_execute', capture_queries)
        self.assertEqual(response.mimetype, 'image/jpeg')
        self.assertEqual(response.headers['Cache-Control'], 'no-store')
        self.assertIn(cover, alice.get('/').get_data(as_text=True))
        self.assertEqual(self.client.get(cover).status_code, 401)
        self.assertEqual(charlie.get(cover).status_code, 404)

        alice_headers, bob_headers = csrf(alice), csrf(bob)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}, headers=alice_headers).status_code, 201)
        self.assertEqual(bob.get(cover).status_code, 404)
        self.assertEqual(bob.put('/api/friends/2', json={}, headers=bob_headers).status_code, 200)
        self.assertEqual(bob.get(cover).data, response.data)
        self.assertEqual(bob.get('/api/friends/2/games').json['games'][0]['custom_cover_url'], cover)
        self.assertEqual(bob.delete('/api/friends/2', json={}, headers=bob_headers).status_code, 200)
        self.assertEqual(bob.get(cover).status_code, 404)

        url = f"/api/games/{game['id']}"
        for invalid in (False, 'x' * (512 * 1024 + 1), b64encode(b'<svg></svg>').decode('ascii')):
            self.assertEqual(alice.put(url, json={'version': 1, 'custom_cover': invalid},
                                       headers=alice_headers).status_code, 400)
        self.assertEqual(alice.put(url, json={'version': 1, 'cover_url': igdb_cover, 'status': 'Gespielt'},
                                   headers=alice_headers).status_code, 200)
        self.assertEqual(alice.get(cover).data, response.data)
        self.assertEqual(alice.put(url, json={'version': 1, 'custom_cover': image('blue')},
                                   headers=alice_headers).status_code, 409)
        self.assertEqual(alice.put(url, json={'version': 2, 'custom_cover': image('blue')},
                                   headers=alice_headers).status_code, 200)
        self.assertEqual(alice.get(cover).status_code, 404)
        new_cover = alice.get('/api/games').json['games'][0]['custom_cover_url']
        self.assertNotEqual(alice.get(new_cover).data, response.data)
        self.assertEqual(alice.put(url, json={'version': 3, 'custom_cover': None}, headers=alice_headers).status_code, 200)
        self.assertNotIn('custom_cover_url', alice.get('/api/games').json['games'][0])
        self.assertEqual(alice.put(url, json={'version': 4, 'custom_cover': image('red')},
                                   headers=alice_headers).status_code, 200)
        self.assertEqual(alice.delete(url, headers=alice_headers).status_code, 200)
        from files.models import GameCover
        with app.app_context():
            self.assertEqual(GameCover.query.count(), 0)

    def test_profile_avatar_preset_photo_and_reset(self):
        alice, bob, _ = self.friend_accounts()
        app.config['WTF_CSRF_ENABLED'] = True
        account_path = '/api/account/avatar'
        session = alice.get('/api/session').json
        self.assertTrue(session['capabilities']['profile_avatars'])
        self.assertIsNone(session['user']['avatar_url'])
        self.assertEqual(len(session['avatar_presets']), 6)
        for preset in session['avatar_presets']:
            with self.client.get(preset['url']) as response:
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.mimetype, 'image/webp')
        headers = {'X-CSRFToken': session['csrf_token']}
        payload = {'preset': 'dungeon-fuchs'}
        self.assertEqual(alice.put(account_path, json=payload).status_code, 400)
        anonymous_headers = {'X-CSRFToken': self.client.get('/api/session').json['csrf_token']}
        self.assertEqual(self.client.put(account_path, json=payload, headers=anonymous_headers).status_code, 401)
        saved = alice.put(account_path, json=payload, headers=headers)
        self.assertEqual(saved.json, {'avatar_preset': 'dungeon-fuchs', 'avatar_url': '/static/avatars/dungeon-fuchs.webp'})
        self.assertIn(saved.json['avatar_url'], alice.get('/').text)
        self.assertEqual(alice.get('/api/session').json['user']['avatar_preset'], 'dungeon-fuchs')
        self.assertIsNone(bob.get('/api/session').json['user']['avatar_url'])

        buffer = BytesIO()
        metadata = Image.Exif()
        metadata[315] = 'Nicht übernehmen'
        Image.new('RGB', (350, 120), 'orange').save(buffer, 'JPEG', exif=metadata)
        uploaded = alice.put(account_path, json={'photo': b64encode(buffer.getvalue()).decode()}, headers=headers)
        self.assertEqual(uploaded.status_code, 200)
        url = uploaded.json['avatar_url']
        self.assertIsNone(uploaded.json['avatar_preset'])
        self.assertTrue(url.startswith('/api/avatars/2/'))
        response = alice.get(url)
        self.assertEqual(response.mimetype, 'image/jpeg')
        self.assertEqual(response.headers['Cache-Control'], 'no-store')
        self.assertEqual(response.headers['X-Content-Type-Options'], 'nosniff')
        with Image.open(BytesIO(response.data)) as photo:
            self.assertEqual(photo.size, (256, 256))
            self.assertFalse(photo.getexif())
        self.assertIn(url, alice.get('/').text)

        for invalid in ({}, {'preset': []}, {'preset': 'https://example.com/image.jpg'},
                        {'preset': 'mondritter', 'user_id': 2}, {'preset': None, 'photo': ''},
                        {'photo': None}, {'photo': '===='}, {'photo': b64encode(b'<svg></svg>').decode()}):
            self.assertEqual(alice.put(account_path, json=invalid, headers=headers).status_code, 400)
        self.assertEqual(alice.put(account_path, json={'photo': 'a' * (140 * 1024)}, headers=headers).status_code, 413)
        self.assertEqual(alice.get(url).status_code, 200)

        self.assertEqual(alice.put(account_path, json={'preset': 'arcade-roboter'}, headers=headers).status_code, 200)
        self.assertEqual(alice.get(url).status_code, 404)
        default = {'avatar_preset': None, 'avatar_url': None}
        self.assertEqual(alice.put(account_path, json={'preset': None}, headers=headers).json, default)
        self.assertEqual(alice.put(account_path, json={'preset': None}, headers=headers).json, default)
        self.assertIsNone(alice.get('/api/session').json['user']['avatar_url'])

    def test_uploaded_avatar_follows_friendship_permissions_and_cascades(self):
        from files.migrations import migrate_game_copies
        from files.models import UserAvatar

        alice, bob, charlie = self.friend_accounts()
        with app.app_context():
            migrate_game_copies()
        self.assertEqual(alice.post('/api/games', json={
            'title': 'Altbestand', 'owned_platform': 'Steam', 'format': 'Digital',
        }).status_code, 201)
        with app.app_context():
            UserAvatar.__table__.drop(db.engine)
            migrate_game_copies()
            migrate_game_copies()
            self.assertEqual(Game.query.filter_by(user_id=2).one().title, 'Altbestand')
            self.assertEqual(UserAvatar.query.count(), 0)
        buffer = BytesIO()
        Image.new('RGB', (24, 24), 'blue').save(buffer, 'JPEG')
        uploaded = alice.put('/api/account/avatar', json={'photo': b64encode(buffer.getvalue()).decode()})
        url = uploaded.json['avatar_url']
        self.assertEqual(self.client.get(url).status_code, 401)
        self.assertEqual(charlie.get(url).status_code, 404)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 201)
        self.assertNotIn('avatar_url', bob.get('/api/friends').json['friends'][0])
        self.assertEqual(bob.get(url).status_code, 404)
        self.assertEqual(bob.put('/api/friends/2', json={}).status_code, 200)
        self.assertEqual(bob.get('/api/friends').json['friends'][0]['avatar_url'], url)
        self.assertEqual(bob.get('/api/friends/2/games').json['user']['avatar_url'], url)
        self.assertEqual(bob.get(url).data, alice.get(url).data)
        self.assertEqual(bob.delete('/api/friends/2', json={}).status_code, 200)
        self.assertEqual(bob.get(url).status_code, 404)
        self.assertEqual(alice.delete('/api/account', json={'current_password': 'password1'}).status_code, 200)
        with app.app_context():
            self.assertEqual(UserAvatar.query.count(), 0)

    def test_friendship_decline_cancel_and_duplicates(self):
        alice, bob, _ = self.friend_accounts()
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 201)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 409)
        self.assertEqual(bob.post('/api/friends', json={'username': 'Alice'}).status_code, 409)
        self.assertEqual(bob.delete('/api/friends/2', json={}).status_code, 200)
        self.assertEqual(alice.get('/api/friends').json['friends'], [])
        self.assertEqual(bob.put('/api/friends/2', json={}).status_code, 404)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 201)
        self.assertEqual(alice.delete('/api/friends/3', json={}).status_code, 200)
        self.assertEqual(bob.post('/api/friends', json={'username': 'Alice'}).status_code, 201)
        self.assertEqual(alice.put('/api/friends/3', json={}).status_code, 200)
        self.assertEqual(alice.put('/api/friends/3', json={}).status_code, 200)
        self.assertEqual(bob.get('/api/friends/2/games').status_code, 200)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 409)

    def test_concurrent_friendship_requests_keep_one_pending_pair(self):
        from files.models import Friendship
        alice, bob, _ = self.friend_accounts()
        barrier = Barrier(2)

        def invite(args):
            client, username = args
            barrier.wait(timeout=10)
            return client.post('/api/friends', json={'username': username}).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            statuses = list(pool.map(invite, [(alice, 'Böb'), (bob, 'Alice')]))
        self.assertEqual(sorted(statuses), [201, 409])
        with app.app_context():
            self.assertEqual(Friendship.query.count(), 1)
            self.assertEqual(Friendship.query.one().status, 'pending')
        self.assertEqual(alice.get('/api/friends/3/games').status_code, 403)
        self.assertEqual(bob.get('/api/friends/2/games').status_code, 403)

    def test_friendship_validation_authentication_and_csrf(self):
        for method, path, body in [('get', '/api/friends', None), ('post', '/api/friends', {}),
                ('put', '/api/friends/2', {}), ('delete', '/api/friends/2', {}),
                ('get', '/api/friends/2/games', None)]:
            self.assertEqual(getattr(self.client, method)(path, json=body).status_code, 401)
        alice, bob, _ = self.friend_accounts()
        for payload in ({}, {'username': []}, {'username': True}, {'username': 'x'},
                {'username': 'x' * 151}, {'username': 'Böb', 'status': 'accepted'}):
            self.assertEqual(alice.post('/api/friends', json=payload).status_code, 400)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Alice'}).status_code, 400)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Nobody'}).status_code, 404)
        self.assertEqual(alice.get('/api/friends?username=Böb').status_code, 400)
        self.assertEqual(alice.get(f'/api/friends/{2**100}/games').status_code, 403)
        self.assertEqual(alice.delete(f'/api/friends/{2**100}', json={}).status_code, 404)
        app.config['WTF_CSRF_ENABLED'] = True
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 400)
        csrf = alice.get('/api/session').json['csrf_token']
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}, headers={'X-CSRFToken': csrf}).status_code, 201)
        self.assertEqual(bob.put('/api/friends/2', json={}).status_code, 400)
        self.assertEqual(alice.delete('/api/friends/3', json={}).status_code, 400)
        self.assertEqual(alice.put('/api/friends/3', json={'status': 'accepted'}, headers={'X-CSRFToken': csrf}).status_code, 400)
        self.assertEqual(alice.get('/api/friends').json['friends'][0]['status'], 'pending')

    def test_friendship_schema_is_additive_and_account_delete_cascades(self):
        from files.models import Friendship
        alice, bob, _ = self.friend_accounts()
        with app.app_context():
            # Simulate an existing server database before the additive new table.
            Friendship.__table__.drop(db.engine)
            db.create_all()
            self.assertEqual(User.query.count(), 4)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 201)
        self.assertEqual(bob.put('/api/friends/2', json={}).status_code, 200)
        self.assertEqual(bob.delete('/api/account', json={'current_password': 'password1'}).status_code, 200)
        self.assertEqual(alice.get('/api/friends').json['friends'], [])
        self.assertEqual(alice.get('/api/friends/3/games').status_code, 403)
        with app.app_context():
            self.assertEqual(Friendship.query.count(), 0)
            self.assertEqual(User.query.count(), 3)

    def test_discovery_requires_login_and_never_changes_collection(self):
        self.assertEqual(self.client.get('/api/discover').status_code, 401)
        self.register()
        self.add_game()
        before = self.client.get('/api/games').json
        feed = {'games': [{'id': 123, 'name': 'Popular', 'popularity_rank': 1}],
                'updated_at': '2026-10-24T12:00:00+00:00', 'stale': False, 'source': 'igdb_visits'}
        with patch('files.routes.games.popular_games', return_value=feed) as upstream:
            response = self.client.get('/api/discover')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json, feed)
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            self.assertEqual(self.client.get('/api/discover?unexpected=1').status_code, 400)
            self.assertEqual(upstream.call_count, 1)
        self.assertEqual(self.client.get('/api/games').json, before)
        page = self.client.get('/').text
        self.assertIn('id="discover" hidden', page)
        self.assertIn('data-view="discover"', page)

    def test_igdb_token_requires_login_csrf_and_is_not_cached(self):
        self.assertEqual(self.client.post('/api/igdb-token', json={}).status_code, 401)
        self.register()
        app.config['WTF_CSRF_ENABLED'] = True
        self.assertEqual(self.client.post('/api/igdb-token', json={}).status_code, 400)
        csrf = self.client.get('/api/session').json['csrf_token']
        with patch('files.routes.session.get_igdb_credentials', return_value={
                'client_id': 'test-client', 'access_token': 'test-token', 'expires_in': 3600}):
            response = self.client.post('/api/igdb-token', json={}, headers={'X-CSRFToken': csrf})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            self.assertEqual(set(response.json), {'client_id', 'access_token', 'expires_in'})
            self.assertEqual(self.client.post('/api/igdb-token', json={'unexpected': True},
                headers={'X-CSRFToken': csrf}).status_code, 400)

    def test_igdb_credentials_cache_lifetime_and_secret_transport(self):
        import files.igdb as igdb
        with app.app_context(), patch.dict(app.config, TWITCH_CLIENT_ID='test-client', TWITCH_CLIENT_SECRET='test-secret'), \
                patch.object(igdb, '_token', None), patch.object(igdb, '_token_expires', 0), \
                patch.object(igdb, '_token_owner', None), patch('files.igdb.time.time', return_value=1000), \
                patch('files.igdb.requests.post') as post:
            post.return_value.json.return_value = {'access_token': 'test-token', 'expires_in': 3600}
            first = igdb.get_igdb_credentials()
            self.assertEqual(first['expires_in'], 3600)
            self.assertEqual(first, igdb.get_igdb_credentials())
            self.assertEqual(post.call_count, 1)
            self.assertNotIn('test-secret', post.call_args.args[0])
            self.assertEqual(post.call_args.kwargs['data']['client_secret'], 'test-secret')
            with patch('files.igdb.requests.get') as get:
                get.return_value.status_code = 401
                post.return_value.json.return_value = {'access_token': 'replacement', 'expires_in': 7200}
                self.assertEqual(igdb.get_igdb_credentials(verify=True)['access_token'], 'replacement')
                self.assertEqual(post.call_count, 2)

    def test_registration_is_case_insensitive_and_first_user_is_admin(self):
        self.empty_accounts()
        response = self.register('Tester')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, '/admin')
        with app.app_context():
            self.assertTrue(User.query.one().is_admin)
        self.client.post('/logout')
        response = self.register('tester', 'password2')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Benutzername existiert bereits', response.get_data(as_text=True))

    def test_concurrent_first_registrations_create_exactly_one_admin(self):
        self.empty_accounts()
        barrier = Barrier(2)

        def synchronized_hash(password):
            result = generate_password_hash(password)
            barrier.wait(timeout=10)
            return result

        def register(username):
            return app.test_client().post('/register', data={
                'username': username, 'password': 'password1', 'password_confirm': 'password1',
            }).status_code

        with patch('files.routes.auth.generate_password_hash', side_effect=synchronized_hash):
            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(list(pool.map(register, ['First', 'Second'])), [302, 302])
        with app.app_context():
            self.assertEqual(User.query.count(), 2)
            self.assertEqual(User.query.filter_by(is_admin=True).count(), 1)

    def test_login_remember_me_is_a_checkbox(self):
        response = self.client.get('/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn('type="checkbox"', response.get_data(as_text=True))
        self.assertIn('for="rememberCheck">Eingeloggt bleiben', response.get_data(as_text=True))

        stylesheet = self.client.get('/static/style.css')
        css = stylesheet.get_data(as_text=True)
        self.assertIn(':not([type="checkbox"])', css)
        self.assertIn('.form-check-input:checked', css)
        stylesheet.close()

    def test_login_ignores_username_case_for_web_and_native_clients(self):
        self.assertEqual(self.register('StraßeÄ', 'CaseSensitive1').status_code, 302)
        self.client.post('/logout')
        for username in ('StraßeÄ', 'straßeä', 'STRASSEÄ', ' sTrAsSeä '):
            for native in (False, True):
                with self.subTest(username=username, native=native):
                    if native:
                        response = self.client.post('/api/session', json={
                            'username': username, 'password': 'CaseSensitive1',
                        })
                        self.assertEqual(response.status_code, 200)
                    else:
                        response = self.client.post('/login', data={
                            'username': username, 'password': 'CaseSensitive1',
                        })
                        self.assertEqual(response.status_code, 302)
                    session = self.client.get('/api/session').json
                    self.assertTrue(session['authenticated'])
                    self.assertEqual(session['user']['username'], 'StraßeÄ')
                    self.client.post('/logout')

        for native in (False, True):
            with self.subTest(wrong_password_case=True, native=native):
                credentials = {'username': 'STRASSEÄ', 'password': 'casesensitive1'}
                if native:
                    self.assertEqual(self.client.post('/api/session', json=credentials).status_code, 401)
                else:
                    response = self.client.post('/login', data=credentials)
                    self.assertIn('Falscher Benutzername oder Passwort.', response.get_data(as_text=True))
                self.assertFalse(self.client.get('/api/session').json['authenticated'])

    def test_login_accepts_registered_username_with_expanding_casefold(self):
        username = 'ß' * 76  # Valid displayed length, but the normalized key has 152 characters.
        self.assertEqual(self.register(username).status_code, 302)
        self.client.post('/logout')
        self.assertEqual(self.client.post('/login', data={
            'username': username, 'password': 'password1',
        }).status_code, 302)
        self.assertEqual(self.client.get('/api/session').json['user']['username'], username)

    def test_login_wait_is_shared_by_username_and_does_not_extend_on_blocked_requests(self):
        self.assertEqual(self.register('StraßeÄ').status_code, 302)
        with patch('files.login_throttle.time', return_value=1000) as clock:
            for attempt in range(4):
                result = app.test_client().post('/api/session', json={'username': 'strasseä', 'password': 'wrong'},
                                                environ_overrides={'REMOTE_ADDR': f'192.0.2.{attempt + 1}'})
                self.assertEqual(result.status_code, 401)
            web = self.client.post('/login', data={'username': ' StraßeÄ ', 'password': 'wrong'})
            self.assertEqual(web.status_code, 429)
            self.assertEqual(web.headers['Retry-After'], '5')
            self.assertIn('warte 5 Sekunden', web.get_data(as_text=True))
            self.assertEqual(web.headers['Cache-Control'], 'no-store')

            fresh = app.test_client()
            login = {'username': 'STRASSEÄ', 'password': 'password1'}
            clock.return_value = 1004.2
            native = fresh.post('/api/session', json=login, environ_overrides={'REMOTE_ADDR': '192.0.2.9'})
            self.assertEqual(native.status_code, 429)
            self.assertEqual(native.headers['Retry-After'], '1')
            self.assertIn('warte 1 Sekunde', native.json['error'])
            self.assertNotIn('X-CSRF-Error', native.headers)
            self.assertFalse(fresh.get('/api/session').json['authenticated'])

            clock.return_value = 1005
            again = fresh.post('/api/session', json={**login, 'password': 'wrong'})
            self.assertEqual(again.status_code, 429)
            self.assertEqual(again.headers['Retry-After'], '10')
            clock.return_value = 1015
            self.assertEqual(fresh.post('/api/session', json=login).status_code, 200)
            self.assertEqual(fresh.post('/api/session', json={**login, 'password': 'wrong'}).status_code, 401)

    def test_login_wait_uses_the_first_untrusted_source_and_does_not_trust_direct_headers(self):
        def attempts(peer, forwarded, name, password='wrong'):
            return app.test_client().post('/api/session', json={'username': name, 'password': password},
                                          headers={'X-Forwarded-For': forwarded}, environ_overrides={'REMOTE_ADDR': peer})

        trusted = (ip_network('10.0.0.2'), ip_network('10.0.0.3'))
        with patch.dict(app.config, {'LOGIN_TRUSTED_PROXIES': trusted}), patch('files.login_throttle.time', return_value=1000) as clock:
            for peer, chain in (('10.0.0.2', '192.0.2.11, 10.0.0.3'), ('192.0.2.12', '')):
                for attempt in range(11):
                    result = attempts(peer, f'198.51.100.{attempt + 1}, {chain}'.rstrip(', '), f'unknown-{attempt}')
                    self.assertEqual(result.status_code, 401)
                # A successful account login cannot clear the failures for a whole IP.
                self.assertEqual(attempts(peer, chain, 'Admin', 'password1').status_code, 200)
                blocked = attempts(peer, chain, 'another-name')
                self.assertEqual(blocked.status_code, 429)
                self.assertEqual(blocked.headers['Retry-After'], '5')

            self.assertEqual(attempts('10.0.0.2', '192.0.2.13', 'Admin', 'password1').status_code, 200)
            clock.return_value = 1301
            self.assertEqual(attempts('192.0.2.12', '', 'another-name').status_code, 401)
            with app.app_context():
                self.assertEqual(db.session.scalar(db.select(db.func.count()).select_from(LoginThrottle)), 2)

    def test_concurrent_login_failures_share_the_same_counter(self):
        ready = Barrier(6, timeout=10)

        def wrong_password(*_):
            ready.wait()
            return False

        def attempt(number):
            return app.test_client().post('/api/session', json={'username': 'Admin', 'password': 'wrong'},
                                          environ_overrides={'REMOTE_ADDR': f'192.0.2.{number + 1}'}).status_code

        with patch('files.login_throttle.check_password_hash', side_effect=wrong_password), \
             patch('files.login_throttle.time', return_value=1000), ThreadPoolExecutor(max_workers=6) as pool:
            self.assertEqual(sorted(pool.map(attempt, range(6))), [401, 401, 401, 401, 429, 429])

    def _security_request(self, client, action, **data):
        token = client.get('/api/session').json['csrf_token']
        return client.post('/api/account/security/totp', json={'action': action, **data},
                           headers={'X-CSRFToken': token})

    def _enable_totp(self, client):
        started = self._security_request(client, 'start', password='password1')
        self.assertEqual(started.status_code, 200, started.json)
        self.assertEqual(started.headers['Cache-Control'], 'no-store')
        self.assertTrue(started.json['qr_png'].startswith('iVBORw0KGgo'))
        authenticator = pyotp.TOTP(started.json['secret'])
        active = self._security_request(client, 'confirm', setup_id=started.json['setup_id'],
                                        code=authenticator.at(1800000000))
        self.assertEqual(active.status_code, 200, active.json)
        self.assertTrue(client.get('/api/session').json['authenticated'])
        codes = active.json['recovery_codes']
        self.assertEqual(len(set(codes)), 10)
        with app.app_context():
            record = db.session.scalar(db.select(AccountSecurity))
            self.assertNotIn(started.json['secret'].encode(), record.secret)
            self.assertTrue(all(code not in record.recovery_hashes for code in codes))
        return authenticator, codes

    def _begin_native_login(self, client, remember=False):
        token = client.get('/api/session').json['csrf_token']
        return client.post('/api/session', json={'username': 'Admin', 'password': 'password1', 'remember': remember},
                           headers={'X-CSRFToken': token})

    def _finish_native_login(self, client, code):
        token = client.get('/api/session').json['csrf_token']
        return client.post('/api/session/totp', json={'code': code}, headers={'X-CSRFToken': token})

    def test_totp_requires_both_factors_and_revokes_old_web_and_remembered_sessions(self):
        app.config['WTF_CSRF_ENABLED'] = True
        admin = self.admin_client()
        previous = app.test_client()
        self.assertEqual(self._begin_native_login(previous, remember=True).status_code, 200)
        with patch('files.two_factor.time', return_value=1800000000) as clock:
            otp, _ = self._enable_totp(admin)
            self.assertFalse(previous.get('/api/session').json['authenticated'])
            previous.delete_cookie('session')
            self.assertFalse(previous.get('/api/session').json['authenticated'])

            native = app.test_client()
            challenge = self._begin_native_login(native, remember=True)
            self.assertEqual(challenge.status_code, 403, challenge.json)
            self.assertEqual(challenge.json['code'], 'totp_required')
            self.assertIsNone(native.get_cookie('remember_token'))
            self.assertEqual(native.get('/api/admin/overview').status_code, 401)
            self.assertEqual(native.post('/api/session/totp', json={'code': otp.at(clock.return_value)}).status_code, 400)
            self.assertEqual(self._finish_native_login(native, otp.at(clock.return_value)).status_code, 403)

            clock.return_value += 30
            native_code = otp.at(clock.return_value)
            authenticated = native.post('/api/session/totp', json={'code': native_code},
                                        headers={'X-CSRFToken': challenge.json['csrf_token']})
            self.assertEqual(authenticated.status_code, 200, authenticated.json)
            self.assertTrue(authenticated.json['authenticated'])
            native.delete_cookie('session')
            self.assertTrue(native.get('/api/session').json['authenticated'])

            browser = app.test_client()
            token = browser.get('/api/session').json['csrf_token']
            initial = browser.post('/login', data={'username': 'Admin', 'password': 'password1', 'csrf_token': token})
            self.assertEqual(initial.location, '/login/totp')
            self.assertIn('Authenticator-App', browser.get(initial.location).get_data(as_text=True))
            token = browser.get('/api/session').json['csrf_token']
            self.assertEqual(browser.post(initial.location, data={'code': native_code, 'csrf_token': token}).status_code, 403)
            clock.return_value += 30
            self.assertEqual(browser.post(initial.location, data={'code': otp.at(clock.return_value), 'csrf_token': token}).location,
                             '/admin')

    def test_totp_recovery_codes_are_single_use_rotatable_and_can_restore_access(self):
        admin = self.admin_client()
        with patch('files.two_factor.time', return_value=1800000000) as clock:
            otp, initial_codes = self._enable_totp(admin)
            clock.return_value += 30
            rotation = self._security_request(admin, 'recover', password='password1', code=otp.at(clock.return_value))
            self.assertEqual(rotation.status_code, 200, rotation.json)
            rotated = rotation.json['recovery_codes']
            self.assertFalse(set(initial_codes) & set(rotated))

            first, second = app.test_client(), app.test_client()
            for client in (first, second):
                self.assertEqual(self._begin_native_login(client).status_code, 403)
            self.assertEqual(self._finish_native_login(first, initial_codes[0]).status_code, 403)
            self.assertEqual(self._finish_native_login(first, rotated[0].lower().replace('-', '')).status_code, 200)
            self.assertEqual(self._finish_native_login(second, rotated[0]).status_code, 403)
            self.assertEqual(self._security_request(admin, 'disable', password='password1', code='').status_code, 403)
            self.assertTrue(first.get('/api/account/security').json['recent_recovery'])
            disabled = self._security_request(first, 'disable', password='password1', code='')
            self.assertEqual(disabled.status_code, 200, disabled.json)
            self.assertFalse(admin.get('/api/session').json['authenticated'])
            self.assertFalse(first.get('/api/account/security').json['enabled'])
            self.assertEqual(self._finish_native_login(second, rotated[1]).status_code, 410)
            self.assertEqual(self._begin_native_login(second).status_code, 200)

    def test_totp_challenge_expires_and_code_attempt_limits_are_shared(self):
        with patch('files.two_factor.time', return_value=1800000000) as clock:
            otp, _ = self._enable_totp(self.admin_client())
            client = app.test_client()
            self.assertEqual(self._begin_native_login(client).status_code, 403)
            for _ in range(4):
                self.assertEqual(self._finish_native_login(client, 'ungueltig').status_code, 403)
            token = self.client.get('/api/session').json['csrf_token']
            browser = self.client.post('/login', data={'username': 'Admin', 'password': 'password1', 'csrf_token': token})
            self.assertEqual(browser.location, '/login/totp')
            token = self.client.get('/api/session').json['csrf_token']
            limited = self.client.post('/login/totp', data={'csrf_token': token, 'code': 'ungueltig'})
            self.assertEqual(limited.status_code, 429)
            self.assertEqual(limited.headers['Retry-After'], '5')
            self.assertEqual(self._finish_native_login(client, otp.at(clock.return_value + 30)).status_code, 429)
            clock.return_value += 301
            self.assertEqual(self._finish_native_login(client, otp.at(clock.return_value)).status_code, 410)

    def test_simultaneous_recovery_requests_can_consume_a_code_only_once(self):
        with patch('files.two_factor.time', return_value=1800000000):
            _, codes = self._enable_totp(self.admin_client())
            browsers = [app.test_client(), app.test_client()]
            for browser in browsers:
                self.assertEqual(self._begin_native_login(browser).status_code, 403)
            ready = Barrier(2, timeout=5)

            def use_code(browser):
                ready.wait()
                return self._finish_native_login(browser, codes[0]).status_code

            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(sorted(pool.map(use_code, browsers)), [200, 403])

    def test_totp_tables_are_added_to_an_existing_database(self):
        from files.migrations import migrate_game_copies
        from files.models import TotpChallenge

        with app.app_context():
            migrate_game_copies()
        self.register()
        self.assertEqual(self.add_game().status_code, 201)
        saved = self.client.get('/api/games').json
        with app.app_context():
            TotpChallenge.__table__.drop(db.engine)
            AccountSecurity.__table__.drop(db.engine)
            migrate_game_copies()
            migrate_game_copies()
        self.assertEqual(self.client.get('/api/account/security').status_code, 401)
        self.client.post('/login', data={'username': 'Tester', 'password': 'password1'})
        self.assertFalse(self.client.get('/api/account/security').json['enabled'])
        self.assertEqual(self.client.get('/api/games').json, saved)

    def test_native_session_login_logout_and_csrf_rotation(self):
        self.register()
        self.client.post('/logout')
        app.config['WTF_CSRF_ENABLED'] = True
        anonymous = self.client.get('/api/session')
        self.assertEqual(anonymous.headers['Cache-Control'], 'no-store')
        self.assertFalse(anonymous.json['authenticated'])
        token = anonymous.json['csrf_token']
        self.assertEqual(self.client.post('/api/session', json={
            'username': 'Tester', 'password': 'password1',
        }).status_code, 400)
        logged_in = self.client.post('/api/session', json={
            'username': 'tester', 'password': 'password1', 'remember': True,
        }, headers={'X-CSRFToken': token})
        self.assertEqual(logged_in.status_code, 200)
        self.assertTrue(logged_in.json['authenticated'])
        self.assertEqual(logged_in.json['user']['username'], 'Tester')
        self.assertNotIn('password', logged_in.json['user'])
        self.assertNotEqual(logged_in.json['csrf_token'], token)
        self.assertTrue(any('remember_token=' in cookie for cookie in logged_in.headers.getlist('Set-Cookie')))
        self.assertEqual(self.client.get('/api/games').status_code, 200)
        logged_out = self.client.delete('/api/session', headers={'X-CSRFToken': logged_in.json['csrf_token']})
        self.assertEqual(logged_out.status_code, 200)
        self.assertFalse(logged_out.json['authenticated'])
        self.assertIsNone(logged_out.json['user'])
        self.assertTrue(any('remember_token=;' in cookie for cookie in logged_out.headers.getlist('Set-Cookie')))
        self.assertEqual(self.client.get('/api/games').status_code, 401)

    def test_native_api_requires_authentication_and_isolates_collections(self):
        unauthorized = self.client.get('/api/games')
        self.assertEqual(unauthorized.status_code, 401)
        self.assertIsNotNone(unauthorized.json['error'])
        self.register('First')
        self.add_game('Private First', 11)
        self.client.post('/logout')
        self.register('Second')
        self.add_game('Private Second', 22)
        response = self.client.get('/api/games')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Cache-Control'], 'no-store')
        self.assertEqual([game['title'] for game in response.json['games']], ['Private Second'])
        self.assertEqual(response.json['platforms'], sorted(PLATFORMS))
        self.assertIn('version', response.json['games'][0])

    def test_native_https_login_keeps_strict_csrf_referrer_check(self):
        self.register()
        self.client.post('/logout')
        app.config['WTF_CSRF_ENABLED'] = True
        token = self.client.get('/api/session', base_url='https://localhost').json['csrf_token']
        payload = {'username': 'Tester', 'password': 'password1'}
        self.assertEqual(self.client.post('/api/session', base_url='https://localhost', json=payload,
                         headers={'X-CSRFToken': token}).status_code, 400)
        response = self.client.post('/api/session', base_url='https://localhost', json=payload,
                                    headers={'X-CSRFToken': token, 'Referer': 'https://localhost/'})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json['authenticated'])

    def test_native_login_rejects_invalid_json_and_bad_credentials(self):
        self.register()
        self.client.post('/logout')
        for payload in ([], {'username': ['Tester'], 'password': 'password1'},
                        {'username': 'Tester', 'password': 'password1', 'remember': 'false'},
                        {'username': 'Tester', 'password': 'password1', 'extra': True}):
            self.assertEqual(self.client.post('/api/session', json=payload).status_code, 400)
        for username, password in [('Missing', 'password1'), ('Tester', 'wrong')]:
            self.assertEqual(self.client.post('/api/session', json={
                'username': username, 'password': password,
            }).status_code, 401)
        self.assertFalse(self.client.get('/api/session').json['authenticated'])

    def test_csrf_rejects_state_change_without_token(self):
        app.config['WTF_CSRF_ENABLED'] = True
        response = self.client.post('/register', data={
            'username': 'Tester',
            'password': 'password1',
            'password_confirm': 'password1',
        })
        self.assertEqual(response.status_code, 400)

    def test_csrf_token_endpoint_and_api_marker(self):
        self.register()
        app.config['WTF_CSRF_ENABLED'] = True

        rejected = self.client.post('/api/games', json={})
        self.assertEqual(rejected.status_code, 400)
        self.assertEqual(rejected.headers.get('X-CSRF-Error'), '1')

        token_response = self.client.get('/api/csrf-token')
        self.assertEqual(token_response.status_code, 200)
        self.assertEqual(token_response.headers.get('Cache-Control'), 'no-store')
        token = token_response.get_json()['csrf_token']

        accepted = self.client.post('/api/games', json={
            'title': 'CSRF-Testspiel',
            'owned_platform': 'Steam',
            'format': 'Digital',
            'status': 'Gespielt',
            'rating': '7',
        }, headers={'X-CSRFToken': token})
        self.assertEqual(accepted.status_code, 201, accepted.get_json())

    def test_game_duplicate_stale_update_and_account_cascade_delete(self):
        self.register()
        first = self.add_game()
        self.assertEqual(first.status_code, 201, first.get_json())
        self.assertEqual(self.add_game().status_code, 409)

        with app.app_context():
            game = Game.query.one()
            game_id = game.id
            version = game.version

        payload = {
            'title': 'Geändert',
            'owned_platform': 'Steam',
            'format': 'Digital',
            'status': 'Gespielt',
            'rating': '9',
            'version': version,
        }
        updated = self.client.put(f'/api/games/{game_id}', json=payload)
        self.assertEqual(updated.status_code, 200, updated.get_json())
        self.assertEqual(self.client.put(f'/api/games/{game_id}', json=payload).status_code, 409)

        deleted = self.client.delete('/api/account', json={'current_password': 'password1'})
        self.assertEqual(deleted.status_code, 200, deleted.get_json())
        with app.app_context():
            self.assertEqual(User.query.count(), 1)
            self.assertEqual(Game.query.count(), 0)
            self.assertEqual(GamePlatformOwnership.query.count(), 0)

    def test_url_allowlist(self):
        self.register()
        response = self.client.post('/api/games', json={
            'title': 'Unsicher',
            'owned_platform': 'Steam',
            'format': 'Digital',
            'status': 'Nicht gespielt',
            'cover_url': 'javascript:alert(1)',
        })
        self.assertEqual(response.status_code, 400)

    def test_game_metadata_and_create_version_are_validated(self):
        self.register()
        base = {
            'title': 'Metadaten-Test',
            'owned_platform': 'Steam',
            'format': 'Digital',
            'status': 'Nicht gespielt',
        }
        for field, value in (
            ('release_date', 'kein-jahr'),
            ('release_date', '1899'),
            ('release_date', '2101'),
            ('age_rating', 'frei erfunden'),
            ('version', 99),
        ):
            response = self.client.post('/api/games', json={**base, field: value})
            self.assertEqual(response.status_code, 400, (field, value, response.get_json()))

        valid = self.client.post('/api/games', json={
            **base, 'release_date': '2026', 'age_rating': 'PEGI 18',
        })
        self.assertEqual(valid.status_code, 201, valid.get_json())

    def test_api_not_found_is_json(self):
        self.register()
        response = self.client.put('/api/games/999999', json={'title': 'Nicht vorhanden', 'version': 1})
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.content_type, 'application/json')
        self.assertIn('error', response.get_json())

    def test_age_rating_prefers_usk_then_pegi(self):
        ratings = [
            {'organization': {'name': 'PEGI'}, 'rating_category': {'rating': '16'}},
            {'organization': {'name': 'USK'}, 'rating_category': {'rating': '12'}},
        ]
        self.assertEqual(get_preferred_age_rating(ratings), 'USK 12')
        self.assertEqual(get_preferred_age_rating(ratings[:1]), 'PEGI 16')

    def test_classic_platforms_are_available(self):
        expected = {
            'Nintendo Entertainment System (NES)',
            'Super Nintendo Entertainment System (SNES)',
            'Nintendo 64 (N64)',
            'GameCube', 'Game Boy', 'Game Boy Color', 'Game Boy Advance',
            'Sega Game Gear', 'Sega Mega Drive', 'Sega Dreamcast',
            'Sega Mega CD', 'Sega Master System', 'Wii', 'Wii U',
        }
        self.assertTrue(expected.issubset(PLATFORMS))

    @patch('files.routes.games.requests.post')
    @patch('files.routes.games.get_igdb_token', return_value='test-token')
    def test_igdb_search_can_be_limited_by_release_year(self, _, post):
        self.register()
        app.config.update(TWITCH_CLIENT_ID='test-client', TWITCH_CLIENT_SECRET='test-secret')
        igdb_response = Mock()
        igdb_response.json.return_value = []
        post.return_value = igdb_response

        response = self.client.post('/api/search', json={'query': 'Zelda', 'release_year': '1998'})

        self.assertEqual(response.status_code, 200, response.get_json())
        request_body = post.call_args.kwargs['data']
        self.assertIn('search "Zelda";', request_body)
        self.assertIn('where first_release_date >= 883612800', request_body)
        self.assertIn('first_release_date < 915148800', request_body)

        invalid = self.client.post('/api/search', json={'query': 'Zelda', 'release_year': '1899'})
        self.assertEqual(invalid.status_code, 400)

    @patch('files.routes.games.requests.post')
    @patch('files.routes.games.get_igdb_token', return_value='test-token')
    def test_igdb_search_combines_type_year_and_id(self, _, post):
        self.register()
        app.config.update(TWITCH_CLIENT_ID='test-client', TWITCH_CLIENT_SECRET='test-secret')
        post.return_value.json.return_value = []
        response = self.client.post('/api/search', json={
            'query': 'Battlefield 6', 'release_year': '2025', 'game_type': 0,
        })
        self.assertEqual(response.status_code, 200, response.json)
        body = post.call_args.kwargs['data']
        self.assertIn('where game_type = 0 & first_release_date >= 1735689600 & first_release_date < 1767225600;', body)
        self.assertEqual(body.count('where '), 1)
        self.assertTrue(body.endswith('limit 10;'))
        for game_type in range(15):
            with self.subTest(game_type=game_type):
                response = self.client.post('/api/search', json={'query': 'Spiel', 'game_type': game_type})
                self.assertEqual(response.status_code, 200)
                self.assertIn(f'where game_type = {game_type};', post.call_args.kwargs['data'])
        response = self.client.post('/api/search', json={'query': '317407', 'game_type': 1})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(post.call_args.kwargs['data'].startswith('where id = 317407 & game_type = 1;'))
        for extra in ({}, {'game_type': None}):
            response = self.client.post('/api/search', json={'query': 'Spiel', **extra})
            self.assertEqual(response.status_code, 200)
            self.assertNotIn('game_type', post.call_args.kwargs['data'])

    @patch('files.routes.games.requests.post')
    @patch('files.routes.games.get_igdb_token')
    def test_igdb_search_rejects_invalid_types_before_upstream_call(self, token, post):
        self.register()
        for value in (-1, 15, True, False, 1.5, 0.0, '0', '', [], {}, '0; limit 500;'):
            with self.subTest(value=value):
                response = self.client.post('/api/search', json={'query': 'Spiel', 'game_type': value})
                self.assertEqual(response.status_code, 400, response.json)
        token.assert_not_called()
        post.assert_not_called()

    def test_index_loads_modular_frontend(self):
        response = self.client.post('/register', data={
            'username': 'Tester',
            'password': 'password1',
            'password_confirm': 'password1',
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn('/static/js/main.js', response.get_data(as_text=True))
        self.assertIn('id="dekuDealsBtn"', response.get_data(as_text=True))
        self.assertIn('id="filterMinRating"', response.get_data(as_text=True))
        self.assertIn('id="coverTitlePosition"', response.get_data(as_text=True))
        self.assertIn('<option value="below">Unter dem Cover</option>', response.get_data(as_text=True))
        self.assertIn('<option value="inside">Im Cover</option>', response.get_data(as_text=True))
        self.assertIn('id="releaseYearSearch"', response.get_data(as_text=True))
        self.assertIn('id="gameTypeSearch"', response.get_data(as_text=True))
        self.assertIn('<option value="0">Spielevollversion</option>', response.get_data(as_text=True))
        self.assertIn('Nintendo Entertainment System (NES)', response.get_data(as_text=True))
        self.assertNotIn('rel="manifest"', response.get_data(as_text=True))
        self.assertNotIn('mobile-web-app-capable', response.get_data(as_text=True))
        self.assertNotIn('apple-touch-icon', response.get_data(as_text=True))
        self.assertNotIn('id="settings-tab-app"', response.get_data(as_text=True))
        self.assertIn('id="settings-tab-info"', response.get_data(as_text=True))
        self.assertIn('account-logout-action', response.get_data(as_text=True))
        self.assertIn('id="logoutForm" class="d-none"', response.get_data(as_text=True))
        self.assertIn('aria-current="page"', response.get_data(as_text=True))
        self.assertIn('class="filter-panel-content"', response.get_data(as_text=True))
        static_response = self.client.get('/static/js/main.js')
        self.assertEqual(static_response.status_code, 200)
        self.assertNotIn('pwa.js', static_response.get_data(as_text=True))
        static_response.close()
        games_script = self.client.get('/static/js/games.js')
        self.assertIn('https://www.dekudeals.com/search?q=', games_script.get_data(as_text=True))
        self.assertIn('if (id) data.version =', games_script.get_data(as_text=True))
        games_script.close()
        ui_script = self.client.get('/static/js/ui.js')
        self.assertIn("rating >= minimumRating", ui_script.get_data(as_text=True))
        self.assertIn('copy.platform === platform', ui_script.get_data(as_text=True))
        ui_script.close()

        igdb_response = self.client.get('/static/js/igdb-search.js')
        igdb_script = igdb_response.get_data(as_text=True)
        self.assertIn('requestSequence', igdb_script)
        self.assertIn('activeController.signal.aborted', igdb_script)
        igdb_response.close()
        account_response = self.client.get('/static/js/account.js')
        account_script = account_response.get_data(as_text=True)
        self.assertIn('themeSaveQueue', account_script)
        self.assertIn('latestThemeRequest', account_script)
        account_response.close()

    def test_web_pwa_assets_are_gone(self):
        for path in (
            '/service-worker.js',
            '/static/manifest.webmanifest',
            '/static/js/pwa.js',
            '/static/service-worker.js',
            '/static/offline.html',
            '/static/icons/apple-touch-icon-180.png',
            '/static/icons/app-icon-512.png',
            '/static/icons/app-icon-maskable-512.png',
        ):
            with self.subTest(path=path), self.client.get(path) as asset:
                self.assertEqual(asset.status_code, 404)

        for path in ('/static/icons/app-icon-32.png', '/static/icons/app-icon-192.png'):
            with self.subTest(path=path), self.client.get(path) as asset:
                self.assertEqual(asset.status_code, 200)

    def test_theme_can_be_changed_and_is_rendered(self):
        self.register()
        response = self.client.put('/api/account/theme', json={'theme': 'editorial'})
        self.assertEqual(response.status_code, 200, response.get_json())
        with app.app_context():
            self.assertEqual(User.query.filter_by(username='Tester').one().ui_theme, 'editorial')
        page = self.client.get('/')
        self.assertIn('data-ui-theme="editorial"', page.get_data(as_text=True))
        invalid = self.client.put('/api/account/theme', json={'theme': 'unknown'})
        self.assertEqual(invalid.status_code, 400)

    def manual_payload(self, title='Manuell'):
        return {'title': title, 'owned_platform': 'Steam', 'format': 'Digital',
                'status': 'Nicht gespielt', 'igdb_id': None}

    def test_idempotent_create_replays_after_lost_response_and_detects_key_reuse(self):
        self.register()
        key = {'Idempotency-Key': str(uuid4())}
        first = self.client.post('/api/games', json=self.manual_payload(), headers=key)
        retry = self.client.post('/api/games', json=self.manual_payload(), headers=key)
        self.assertEqual(first.status_code, 201)
        self.assertEqual(retry.status_code, 201)
        self.assertEqual(retry.headers.get('Idempotency-Replayed'), '1')
        self.assertEqual(first.json, retry.json)
        mismatch = self.client.post('/api/games', json=self.manual_payload('Anders'), headers=key)
        self.assertEqual(mismatch.status_code, 409)
        with app.app_context():
            self.assertEqual(Game.query.count(), 1)
            self.assertEqual(GameWriteReceipt.query.count(), 1)

    def test_idempotent_updates_and_deletes_replay_without_mutating_twice(self):
        self.register()
        self.add_game()
        game = self.client.get('/api/games').json['games'][0]
        update = {'version': game['version'], 'title': 'Geändert'}
        key = {'Idempotency-Key': str(uuid4())}
        for _ in range(2):
            self.assertEqual(self.client.put(f"/api/games/{game['id']}", json=update, headers=key).status_code, 200)
        with app.app_context():
            self.assertEqual(Game.query.one().version, game['version'] + 1)
        # A different operation must still honor optimistic version checks.
        self.assertEqual(self.client.put(f"/api/games/{game['id']}", json=update,
                         headers={'Idempotency-Key': str(uuid4())}).status_code, 409)
        key = {'Idempotency-Key': str(uuid4())}
        for _ in range(2):
            self.assertEqual(self.client.delete(f"/api/games/{game['id']}", json={}, headers=key).status_code, 200)
        with app.app_context():
            self.assertEqual(Game.query.count(), 0)
            self.assertEqual(GameWriteReceipt.query.count(), 2)

    def test_failed_idempotent_write_rolls_back_receipt_and_can_be_corrected(self):
        self.register()
        key = {'Idempotency-Key': str(uuid4())}
        self.assertEqual(self.client.post('/api/games', json={'title': 'Invalid'}, headers=key).status_code, 400)
        with app.app_context():
            self.assertEqual(GameWriteReceipt.query.count(), 0)
        self.assertEqual(self.client.post('/api/games', json=self.manual_payload(), headers=key).status_code, 201)
        key = {'Idempotency-Key': str(uuid4())}
        with self.assertLogs(app.logger, level='ERROR'):
            with patch('sqlalchemy.orm.Session.commit', side_effect=SQLAlchemyError('test')):
                response = self.client.post('/api/games', json=self.manual_payload('Rollback'), headers=key)
        self.assertEqual(response.status_code, 503)
        with app.app_context():
            self.assertEqual(Game.query.count(), 1)
            self.assertEqual(GameWriteReceipt.query.count(), 1)
        self.assertEqual(self.client.post('/api/games', json=self.manual_payload('Rollback'), headers=key).status_code, 201)

    def test_idempotency_is_user_scoped_and_receipts_follow_account_deletion(self):
        self.register('First')
        key = {'Idempotency-Key': str(uuid4())}
        self.assertEqual(self.client.post('/api/games', json=self.manual_payload(), headers=key).status_code, 201)
        with app.app_context():
            first_id = User.query.filter_by(username='First').one().id
        self.client.post('/logout')
        self.register('Second')
        self.assertEqual(self.client.post('/api/games', json=self.manual_payload(), headers=key).status_code, 201)
        games = self.client.get('/api/games').json['games']
        self.assertEqual(len(games), 1)
        with app.app_context():
            self.assertEqual(GameWriteReceipt.query.count(), 2)
            db.session.delete(db.session.get(User, first_id))
            db.session.commit()
            self.assertEqual(GameWriteReceipt.query.count(), 1)
            self.assertEqual(Game.query.count(), 1)

    def test_concurrent_idempotent_creates_commit_only_one_game_and_receipt(self):
        self.register()
        cookie = self.client.get_cookie('session').value
        key = {'Idempotency-Key': str(uuid4())}
        barrier = Barrier(2)

        def synchronized_commit(*args, **kwargs):
            barrier.wait(timeout=10)
            return real_commit_changes(*args, **kwargs)

        def create(_):
            client = app.test_client()
            client.set_cookie('session', cookie)
            return client.post('/api/games', json=self.manual_payload(), headers=key).status_code

        with patch('files.routes.games.commit_changes', side_effect=synchronized_commit):
            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(list(pool.map(create, range(2))), [201, 201])
        with app.app_context():
            self.assertEqual(Game.query.count(), 1)
            self.assertEqual(GameWriteReceipt.query.count(), 1)

    def test_idempotency_header_does_not_bypass_authentication_csrf_or_validation(self):
        key = {'Idempotency-Key': str(uuid4())}
        self.assertEqual(self.client.post('/api/games', json=self.manual_payload(), headers=key).status_code, 401)
        self.register()
        for invalid in ['', 'not-a-uuid', str(uuid4()).upper()]:
            self.assertEqual(self.client.post('/api/games', json=self.manual_payload(),
                             headers={'Idempotency-Key': invalid}).status_code, 400)
        app.config['WTF_CSRF_ENABLED'] = True
        self.assertEqual(self.client.post('/api/games', json=self.manual_payload(), headers=key).status_code, 400)
        token = self.client.get('/api/session').json['csrf_token']
        self.assertTrue(self.client.get('/api/session').json['capabilities']['idempotent_game_writes'])
        self.assertEqual(self.client.post('/api/games', json=self.manual_payload(),
                         headers={**key, 'X-CSRFToken': token}).status_code, 201)

    def test_adding_receipt_table_preserves_existing_collection(self):
        self.register()
        self.add_game()
        with app.app_context():
            GameWriteReceipt.__table__.drop(db.engine)
            db.create_all()
            self.assertEqual(Game.query.one().title, 'Testspiel')
            self.assertEqual(GameWriteReceipt.query.count(), 0)
        response = self.client.post('/api/games', json=self.manual_payload(),
                                    headers={'Idempotency-Key': str(uuid4())})
        self.assertEqual(response.status_code, 201)

    def test_invalid_json_values_are_rejected_without_mutation(self):
        self.register()
        invalid_fields = [('format', []), ('status', {}), ('igdb_id', 2**63),
                          ('igdb_id', '²'), ('igdb_id', '9' * 5000),
                          ('rating', '²'), ('rating', False), ('rating', 2.5),
                          ('cover_url', 'https://[broken'),
                          ('cover_url', 'https://images.igdb.com:broken/a')]
        for field, value in invalid_fields:
            with self.subTest(field=field, value=str(value)[:60]):
                response = self.client.post('/api/games', json={**self.manual_payload(), field: value})
                self.assertEqual(response.status_code, 400, response.get_json())
        for theme in ([], {}, None, True):
            self.assertEqual(self.client.put('/api/account/theme', json={'theme': theme}).status_code, 400)
        with app.app_context():
            user_id = User.query.filter_by(username='Tester').one().id
            self.assertEqual(Game.query.count(), 0)
        admin = self.admin_client()
        for username in ([], {}, False, None, ''):
            self.assertEqual(admin.put(f'/api/users/{user_id}', json={'username': username}).status_code, 400)
        self.assertEqual(self.client.put('/api/account', json={
            'username': 'Changed', 'current_password': 'password1', 'new_password': False,
        }).status_code, 400)
        self.assertEqual(self.client.get('/api/games').status_code, 200)

    def test_platform_only_update_advances_version_and_rejects_stale_write(self):
        self.register()
        self.add_game()
        game = self.client.get('/api/games').json['games'][0]
        url = f"/api/games/{game['id']}"
        payload = {'version': game['version'], 'owned_platform': 'GOG.com'}
        key = {'Idempotency-Key': str(uuid4())}
        self.assertEqual(self.client.put(url, json=payload, headers=key).status_code, 200)
        self.assertEqual(self.client.put(url, json=payload, headers=key).status_code, 200)
        self.assertEqual(self.client.put(url, json={**payload, 'owned_platform': 'Steam'}).status_code, 409)
        updated = self.client.get('/api/games').json['games'][0]
        self.assertEqual(updated['version'], game['version'] + 1)
        self.assertEqual(updated['owned_platform'], 'GOG.com')

    def test_concurrent_platform_only_updates_do_not_overwrite_each_other(self):
        self.register()
        self.add_game()
        game = self.client.get('/api/games').json['games'][0]
        cookie = self.client.get_cookie('session').value
        barrier = Barrier(2)

        def synchronized_commit(*args, **kwargs):
            barrier.wait(timeout=10)
            return real_commit_changes(*args, **kwargs)

        def update(platform):
            client = app.test_client()
            client.set_cookie('session', cookie)
            return client.put(f"/api/games/{game['id']}", json={
                'version': game['version'], 'owned_platform': platform,
            }).status_code

        with patch('files.routes.games.commit_changes', side_effect=synchronized_commit):
            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(sorted(pool.map(update, ['GOG.com', 'Switch'])), [200, 409])
        updated = self.client.get('/api/games').json['games'][0]
        self.assertEqual(updated['version'], game['version'] + 1)
        self.assertIn(updated['owned_platform'], ['GOG.com', 'Switch'])

    def test_database_and_unexpected_errors_are_safe_and_traceable(self):
        self.register()
        for error, status in [(SQLAlchemyError('internal-detail'), 503), (RuntimeError('internal-detail'), 500)]:
            for endpoint, url in [('games.list_games', '/api/games'), ('main.index', '/')]:
                with self.subTest(endpoint=endpoint, status=status):
                    with patch.dict(app.view_functions, {endpoint: Mock(side_effect=error)}):
                        with self.assertLogs(app.logger, level='ERROR') as logs:
                            response = self.client.get(url + '?private-query=hidden')
                    self.assertEqual(response.status_code, status)
                    request_id = response.headers['X-Request-ID']
                    self.assertIn(request_id, response.get_data(as_text=True))
                    self.assertIn(request_id, '\n'.join(logs.output))
                    self.assertNotIn('private-query', '\n'.join(logs.output))
                    self.assertNotIn('internal-detail', response.get_data(as_text=True))
                    self.assertEqual(response.headers['Cache-Control'], 'no-store')
                    if url.startswith('/api/'):
                        self.assertEqual(response.json['request_id'], request_id)
        self.assertEqual(self.client.get('/api/games').status_code, 200)

    def test_protocol_errors_and_oversized_resource_ids(self):
        self.register()
        response = self.client.patch('/api/games', json={})
        self.assertEqual(response.status_code, 405)
        self.assertIn('GET', response.headers['Allow'])
        response = self.client.post('/api/search', data='x' * (65 * 1024), content_type='application/json')
        self.assertEqual(response.status_code, 413)
        self.assertIn('64 KiB', response.json['error'])
        response = self.client.post('/api/games', data='x' * (601 * 1024), content_type='application/json')
        self.assertEqual(response.status_code, 413)
        self.assertIn('600 KiB', response.json['error'])
        self.assertEqual(self.client.delete(f'/api/games/{2**100}').status_code, 404)
        self.assertEqual(self.admin_client().delete(f'/api/users/{2**100}').status_code, 404)
        with self.client.session_transaction() as session:
            session['_user_id'] = 'invalid'
            session['_fresh'] = True
        self.assertEqual(self.client.get('/api/games').status_code, 401)

    def test_healthcheck_failure_is_logged_and_sql_parameters_are_hidden(self):
        from sqlalchemy import text
        with patch('sqlalchemy.orm.Session.execute', side_effect=SQLAlchemyError('test')):
            with self.assertLogs(app.logger, level='ERROR') as logs:
                response = self.client.get('/health')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json, {'status': 'unhealthy'})
        self.assertIn(response.headers['X-Request-ID'], '\n'.join(logs.output))
        with app.app_context():
            self.assertTrue(db.engine.hide_parameters)
            try:
                db.session.execute(text('SELECT missing_function(:value)'), {'value': 'sensitive-sentinel'})
            except SQLAlchemyError as error:
                self.assertNotIn('sensitive-sentinel', str(error))
                self.assertIn('parameters hidden', str(error))
            else:
                self.fail('Die ungültige SQL-Abfrage muss fehlschlagen.')
            finally:
                db.session.rollback()
        self.assertEqual(self.client.get('/health').status_code, 200)

    def test_password_write_limits_are_consistent(self):
        with patch('files.routes.auth.generate_password_hash') as generate:
            response = self.register(password='x' * 4097)
            self.assertIn('4096', response.get_data(as_text=True))
            generate.assert_not_called()
        self.register()
        with app.app_context():
            user_id = User.query.filter_by(username='Tester').one().id
        admin = self.admin_client()
        self.assertEqual(admin.put(f'/api/users/{user_id}', json={'password': 'x' * 4097}).status_code, 400)
        self.assertEqual(self.client.put('/api/account', json={
            'username': 'Tester', 'current_password': 'password1', 'new_password': 'x' * 4097,
        }).status_code, 400)
        self.assertEqual(self.client.post('/api/session', json={
            'username': 'Tester', 'password': 'password1',
        }).status_code, 200)

    @patch('files.routes.games.get_igdb_token', return_value='private-token')
    @patch('files.routes.games.requests.post')
    def test_igdb_failures_and_malformed_results(self, post, _):
        import requests
        self.register()
        app.config.update(TWITCH_CLIENT_ID='test-client', TWITCH_CLIENT_SECRET='test-secret')
        for payload in ({}, [None], ['invalid']):
            post.return_value.json.return_value = payload
            with self.assertLogs(app.logger, level='WARNING'):
                response = self.client.post('/api/search', json={'query': 'Zelda'})
            self.assertEqual(response.status_code, 502)
        post.side_effect = requests.Timeout('private-token')
        with self.assertLogs(app.logger, level='WARNING') as logs:
            response = self.client.post('/api/search', json={'query': 'Zelda'})
        self.assertEqual(response.status_code, 502)
        self.assertNotIn('private-token', '\n'.join(logs.output))
        self.assertIn('Timeout', '\n'.join(logs.output))
        for malformed in (True, 5, {'organization': []}, [{'organization': [], 'rating_category': {}}]):
            self.assertEqual(get_preferred_age_rating(malformed), '')

    def test_copy_migration_preserves_legacy_tables_and_is_repeatable(self):
        from files.models import GameCopy, SchemaMigration
        from files.migrations import migrate_game_copies
        alice, bob, _ = self.friend_accounts()
        key = str(uuid4())
        self.assertEqual(alice.post('/api/games', json={'title': 'Altbestand', 'igdb_id': 123,
            'owned_platform': 'PlayStation 4, Steam', 'format': 'Physisch', 'rating': 9},
            headers={'Idempotency-Key': key}).status_code, 201)
        self.assertEqual(bob.post('/api/games', json={'title': 'Anderes Konto',
            'owned_platform': 'Switch', 'format': 'Digital'}).status_code, 201)
        buffer = BytesIO()
        Image.new('RGB', (4, 4), 'blue').save(buffer, format='JPEG')
        old_game = alice.get('/api/games').json['games'][0]
        self.assertEqual(alice.put(f"/api/games/{old_game['id']}", json={'version': old_game['version'],
            'custom_cover': b64encode(buffer.getvalue()).decode()}).status_code, 200)
        self.assertEqual(alice.put('/api/account/game-defaults', json={'game_type': None, 'format': 'Physisch',
            'status': 'Gespielt', 'platforms': ['PlayStation 4']}).status_code, 200)
        self.assertEqual(alice.post('/api/friends', json={'username': 'Böb'}).status_code, 201)
        self.assertEqual(bob.put('/api/friends/2', json={}).status_code, 200)
        with app.app_context():
            # A title without ownership must survive too, without invented copies.
            db.session.add(Game(user_id=2, title='Ohne Besitz', format='Digital'))
            db.session.commit()
            GameCopy.__table__.drop(db.engine)
            SchemaMigration.__table__.drop(db.engine)
            with db.engine.connect() as connection:
                tables = [r[0] for r in connection.exec_driver_sql(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
                before = {t: connection.exec_driver_sql(f'SELECT * FROM "{t}"').fetchall() for t in tables}
            db.create_all()
            migrate_game_copies()
            migrate_game_copies()
            self.assertEqual(GameCopy.query.count(), 3)
            self.assertEqual(SchemaMigration.query.count(), 2)
            self.assertTrue(all(copy.edition == '' for copy in GameCopy.query.all()))
            with db.engine.connect() as connection:
                after = {t: connection.exec_driver_sql(f'SELECT * FROM "{t}"').fetchall() for t in tables}
                self.assertEqual(connection.exec_driver_sql('PRAGMA foreign_key_check').fetchall(), [])
                self.assertEqual(connection.exec_driver_sql('PRAGMA integrity_check').scalar(), 'ok')
            self.assertEqual(before, after)
        game = next(g for g in alice.get('/api/games').json['games'] if g['title'] == 'Altbestand')
        self.assertEqual(game['copies'], [{'platform': p, 'format': 'Physisch', 'edition': '', 'owned_addon_ids': []}
                                         for p in ['PlayStation 4', 'Steam']])
        # A later deliberately empty copy list must not be backfilled on restart.
        self.assertEqual(alice.put(f"/api/games/{game['id']}", json={'version': game['version'], 'copies': []}).status_code, 200)
        with app.app_context():
            migrate_game_copies()
            self.assertEqual(GameCopy.query.filter_by(game_id=game['id']).count(), 0)

    def test_copy_migration_failure_rolls_back_and_concurrent_start_runs_once(self):
        from files.models import GameCopy, SchemaMigration
        from files.migrations import migrate_game_copies
        self.register()
        self.add_game()
        with app.app_context():
            db.session.query(GameCopy).delete()
            db.session.commit()
            with db.engine.begin() as connection:
                connection.exec_driver_sql("CREATE TRIGGER migration_failure BEFORE INSERT ON schema_migration BEGIN SELECT RAISE(ABORT, 'test'); END")
            with self.assertRaises(SQLAlchemyError):
                migrate_game_copies()
            self.assertEqual(GameCopy.query.count(), 0)
            self.assertEqual(SchemaMigration.query.count(), 0)
            with db.engine.begin() as connection:
                connection.exec_driver_sql('DROP TRIGGER migration_failure')
        def migrate():
            with app.app_context():
                migrate_game_copies()
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda _: migrate(), range(2)))
        with app.app_context():
            self.assertEqual(GameCopy.query.count(), 1)
            self.assertEqual(SchemaMigration.query.count(), 2)

    def test_copies_validation_replacement_version_and_legacy_protection(self):
        self.register()
        copies = [dict(platform='PlayStation 4', format='Digital', edition='', owned_addon_ids=[]),
                  dict(platform='PlayStation 4', format='Physisch', edition="Collector's Edition", owned_addon_ids=[])]
        self.assertEqual(self.client.post('/api/games', json={'title': 'Doppelt', 'copies': copies}).status_code, 201)
        game = self.client.get('/api/games').json['games'][0]
        url = f"/api/games/{game['id']}"
        self.assertEqual(game['copies'], copies)
        self.assertEqual(game['owned_platform'], 'PlayStation 4')
        self.assertTrue(self.client.get('/api/session').json['capabilities']['game_copies'])
        for invalid in [None, {}, [True], [{**copies[0], 'extra': 1}], [{**copies[0], 'platform': []}],
                        [{**copies[0], 'format': []}], [{**copies[0], 'edition': None}],
                        [{**copies[0], 'edition': 'x' * 81}], [copies[0]] * 101]:
            self.assertEqual(self.client.put(url, json={'version': 1, 'copies': invalid}).status_code, 400)
        self.assertEqual(self.client.put(url, json={'version': 1, 'copies': copies, 'format': 'Digital'}).status_code, 400)
        self.assertEqual(self.client.put(url, json={'version': 1, 'owned_platform': 'Steam', 'status': 'Gespielt'}).status_code, 409)
        self.assertEqual(self.client.get('/api/games').json['games'][0], game)
        # Status-only updates by older web clients remain safe.
        self.assertEqual(self.client.put(url, json={'version': 1, 'status': 'Gespielt'}).status_code, 200)
        self.assertEqual(self.client.put(url, json={'version': 1, 'copies': []}).status_code, 409)
        self.assertEqual(self.client.put(url, json={'version': 2, 'copies': [copies[1], copies[1]]}).status_code, 200)
        result = self.client.get('/api/games').json['games'][0]
        self.assertEqual(result['copies'], [copies[1], copies[1]])
        self.assertEqual(result['version'], 3)
        self.assertEqual(self.client.put(url, json={'version': 3, 'copies': []}).status_code, 200)
        self.assertEqual(self.client.get('/api/games').json['games'][0]['copies'], [])

    def test_copy_writes_are_atomic_idempotent_and_account_bound(self):
        from files.models import GameCopy
        alice, bob, _ = self.friend_accounts()
        copies = [dict(platform='Steam', format='Digital', edition='<script>test</script>')]
        key = str(uuid4())
        payload = {'title': 'Exemplare', 'copies': copies}
        headers = {'Idempotency-Key': key}
        with patch.object(db.session, 'commit', side_effect=SQLAlchemyError('test')):
            self.assertEqual(alice.post('/api/games', json=payload, headers=headers).status_code, 503)
        with app.app_context():
            self.assertEqual(GameCopy.query.count(), 0)
            self.assertEqual(GameWriteReceipt.query.count(), 0)
        self.assertEqual(alice.post('/api/games', json=payload, headers=headers).status_code, 201)
        self.assertEqual(alice.post('/api/games', json=payload, headers=headers).headers['Idempotency-Replayed'], '1')
        game = alice.get('/api/games').json['games'][0]
        url = f"/api/games/{game['id']}"
        self.assertEqual(bob.put(url, json={'version': 1, 'copies': []}).status_code, 403)
        self.assertNotIn('<script>test</script>', alice.get('/').text)
        with patch.object(db.session, 'commit', side_effect=SQLAlchemyError('test')):
            self.assertEqual(alice.put(url, json={'version': 1, 'copies': []}).status_code, 503)
        self.assertEqual(alice.get('/api/games').json['games'][0], game)
        self.assertEqual(alice.delete(url).status_code, 200)
        with app.app_context():
            self.assertEqual(GameCopy.query.count(), 0)

    def test_legacy_offline_receipt_survives_copy_changes(self):
        self.register()
        key = str(uuid4())
        payload = {'title': 'Altclient', 'owned_platform': 'Steam', 'format': 'Digital'}
        self.assertEqual(self.client.post('/api/games', json=payload, headers={'Idempotency-Key': key}).status_code, 201)
        game = self.client.get('/api/games').json['games'][0]
        url = f"/api/games/{game['id']}"
        # Legacy edits still work when the old schema can represent all copies.
        self.assertEqual(self.client.put(url, json={'version': 1, 'owned_platform': 'Switch', 'format': 'Physisch'}).status_code, 200)
        copies = [dict(platform='Switch', format='Physisch', edition='Special')]
        self.assertEqual(self.client.put(url, json={'version': 2, 'copies': copies}).status_code, 200)
        replay = self.client.post('/api/games', json=payload, headers={'Idempotency-Key': key})
        self.assertEqual(replay.headers['Idempotency-Replayed'], '1')
        self.assertEqual(self.client.get('/api/games').json['games'][0]['copies'], [dict(copies[0], owned_addon_ids=[])])


if __name__ == '__main__':
    unittest.main()
