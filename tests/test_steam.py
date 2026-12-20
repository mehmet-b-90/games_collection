from datetime import datetime, timezone
import os
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlencode, urlsplit


STEAM_ID = '76561198000000001'
KEY = 'local-config-not-a-real-key'


class SteamImportTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        with patch.dict(os.environ, {'SECRET_KEY': 'steam-tests', 'DATABASE_PATH': f'{directory.name}/test.db',
                                     'STEAM_WEB_API_KEY': KEY, 'STEAM_PUBLIC_URL': ''}):
            from files.app import create_app
            from files.extensions import db

            self.db = db
            self.app = create_app()
        self.app.config['TESTING'] = True
        with self.app.app_context():
            self.addCleanup(self.db.engine.dispose)
        self.register('Admin')
        self.client = self.register('Alice')

    def register(self, username):
        client = self.app.test_client()
        token = client.get('/api/session').json['csrf_token']
        response = client.post('/register', data={'username': username, 'password': 'password1',
                                                  'password_confirm': 'password1', 'csrf_token': token})
        self.assertEqual(response.status_code, 302)
        return client

    def api(self, path, data, method='POST', client=None):
        client = client or self.client
        token = client.get('/api/session').json['csrf_token']
        return client.open(path, method=method, json=data, headers={'X-CSRFToken': token})

    def start_link(self, client):
        token = client.get('/api/session').json['csrf_token']
        response = client.post('/steam/connect', data={'csrf_token': token})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlsplit(response.location).hostname, 'steamcommunity.com')
        return parse_qs(urlsplit(response.location).query)['openid.return_to'][0]

    def assertion(self, return_to, steam_id=STEAM_ID):
        from files.steam import OPENID_ENDPOINT, OPENID_NS

        identity = f'https://steamcommunity.com/openid/id/{steam_id}'
        return {
            'openid.ns': OPENID_NS, 'openid.mode': 'id_res', 'openid.op_endpoint': OPENID_ENDPOINT,
            'openid.return_to': return_to, 'openid.claimed_id': identity, 'openid.identity': identity,
            'openid.assoc_handle': 'provider-handle', 'openid.sig': 'provider-signature',
            'openid.response_nonce': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') + 'nonce',
            'openid.signed': 'op_endpoint,return_to,response_nonce,assoc_handle,claimed_id,identity',
        }

    def callback(self, client, return_to, **changes):
        values = {**self.assertion(return_to), **changes}
        return client.get(return_to + '&' + urlencode(values), follow_redirects=True)

    def link(self, client=None):
        client = client or self.client
        with patch('files.steam.requests.post', return_value=Mock(status_code=200, text='is_valid:true\n')) as verification, \
                patch('files.routes.steam.steam_display_name', return_value='Steam Account'):
            return_to = self.start_link(client)
            response = self.callback(client, return_to)
        self.assertEqual(verification.call_args.kwargs['data']['openid.mode'], 'check_authentication')
        self.assertFalse(verification.call_args.kwargs['allow_redirects'])
        return return_to, response

    def preview(self, library, metadata):
        with patch('files.steam_import.fetch_library', return_value=library) as fetch, \
                patch('files.steam_import.find_igdb_games', return_value=metadata):
            response = self.api('/api/steam/preview', {})
        fetch.assert_called_once_with(STEAM_ID)
        self.assertEqual(response.status_code, 200, response.json)
        return response.json

    def import_games(self, preview, *app_ids, client=None):
        return self.api('/api/steam/import', {'preview_id': preview['preview_id'], 'app_ids': list(app_ids)}, client=client)

    def test_openid_state_signature_and_replay_bind_one_steam_account(self):
        second = self.register('Bob')
        return_to = self.start_link(self.client)
        with patch('files.steam.requests.post') as request:
            self.assertIn('gehört nicht zu dieser Sitzung'.encode(), self.callback(second, return_to).data)
            invalid = self.callback(self.client, return_to, **{'openid.return_to': 'https://other.invalid'})
            self.assertIn(b'nicht best\xc3\xa4tigt', invalid.data)
            request.assert_not_called()
        return_to, response = self.link()
        self.assertIn(b'Steam-Konto verbunden.', response.data)
        self.assertNotIn(KEY.encode(), response.data)
        self.assertEqual(self.client.get('/api/steam').json['account'], {'display_name': 'Steam Account'})
        with patch('files.steam.requests.post') as request:
            self.callback(self.client, return_to)
            request.assert_not_called()
        _, response = self.link(second)
        self.assertIn(b'bereits mit einem anderen', response.data)
        self.assertIsNone(second.get('/api/steam').json['account'])

    def test_android_browser_link_requires_same_game_collection_account(self):
        url = self.client.get('/api/steam').json['browser_path']
        second = self.register('Bob')
        response = second.get(url)
        self.assertEqual(response.status_code, 403)
        self.assertNotIn(b'Mit Steam anmelden', response.data)
        browser = self.app.test_client()
        response = browser.get(url)
        self.assertEqual(response.location, '/login')
        token = browser.get('/api/session').json['csrf_token']
        response = browser.post('/login', data={'username': 'Alice', 'password': 'password1', 'csrf_token': token})
        self.assertEqual(response.location, url)
        self.assertIn(b'Mit Steam anmelden', browser.get(url).data)

    def test_preview_selected_games_only_and_exact_replay(self):
        from files.models import IgdbAddonCatalog

        self.link()
        with self.app.app_context():
            entry = dict(id=12, title='Zusatz', kind='dlc', year=None)
            self.db.session.add(IgdbAddonCatalog(igdb_id=123, checked_at=0, active_ids=[], entries={'12': entry}))
            self.db.session.commit()
        self.api('/api/games', {'title': 'Vorhanden', 'igdb_id': 123, 'status': 'Gespielt', 'playtime_minutes': 14,
                               'copies': [{'platform': 'PlayStation 5', 'format': 'Physisch',
                                           'edition': 'Deluxe', 'owned_addon_ids': [12]}]})
        self.api('/api/games', {'title': 'Ohne Steam-Zeit', 'igdb_id': 124, 'status': 'Gespielt', 'playtime_minutes': 44,
                               'copies': [{'platform': 'Steam', 'format': 'Digital', 'edition': ''}]})
        library = {1: {'title': 'Steam-Titel', 'minutes': 120},
                   2: {'title': 'Neues Spiel', 'minutes': 0},
                   3: {'title': 'Überspringen', 'minutes': 10},
                   4: {'title': 'Ohne Steam-Zeit', 'minutes': None}}
        matches = {1: {'igdb_id': 123, 'genres': ['Shooter'], 'themes': ['Action']},
                   2: {'igdb_id': 125, 'genres': ['Adventure'], 'themes': []}, 4: {'igdb_id': 124}}
        preview = self.preview(library, matches)
        self.assertEqual(preview['account_name'], 'Steam Account')
        entries = {entry['app_id']: entry for entry in preview['games']}
        self.assertEqual(entries[1]['previous_minutes'], 14)
        self.assertEqual(entries[1]['minutes'], 120)
        self.assertTrue(entries[1]['add_copy'])
        self.assertIsNone(entries[4]['minutes'])
        self.assertEqual(len(self.client.get('/api/games').json['games']), 2)

        for app_ids in ((1, 2, 4), (4, 2, 1)):
            self.assertEqual(self.import_games(preview, *app_ids).json, {'imported': 3})
        self.assertEqual(self.import_games(preview, 3).status_code, 409)
        next_preview = self.preview(library, matches)
        self.assertEqual(self.import_games(next_preview, 1, 2, 4).json, {'imported': 3})
        games = {game['title']: game for game in self.client.get('/api/games').json['games']}
        self.assertEqual(set(games), {'Vorhanden', 'Neues Spiel', 'Ohne Steam-Zeit'})
        self.assertEqual(games['Vorhanden']['playtime_minutes'], 120)
        self.assertEqual(games['Vorhanden']['version'], 2)
        self.assertEqual(games['Vorhanden']['copies'], [
            {'platform': 'PlayStation 5', 'format': 'Physisch', 'edition': 'Deluxe', 'owned_addon_ids': [12]},
            {'platform': 'Steam', 'format': 'Digital', 'edition': '', 'owned_addon_ids': []},
        ])
        self.assertEqual(games['Neues Spiel']['playtime_minutes'], 0)
        self.assertEqual(games['Neues Spiel']['genres'], ['Adventure'])
        self.assertEqual(games['Vorhanden']['genres'], ['Shooter'])
        self.assertEqual(games['Vorhanden']['themes'], ['Action'])
        self.assertEqual(games['Neues Spiel']['themes'], [])
        self.assertEqual(games['Neues Spiel']['status'], 'Nicht gespielt')
        self.assertEqual(games['Ohne Steam-Zeit']['playtime_minutes'], 44)

    def test_steam_minutes_set_status_for_new_and_existing_games(self):
        self.link()
        copies = [{'platform': 'Steam', 'format': 'Digital', 'edition': ''}]
        for app_id, minutes in ((1, 15), (2, 4), (3, 10)):
            self.assertEqual(self.api('/api/games', {
                'title': f'Bestand {app_id}', 'igdb_id': app_id, 'status': 'Gespielt',
                'playtime_minutes': minutes, 'copies': copies,
            }).status_code, 201)
        originals = {game['igdb_id']: game for game in self.client.get('/api/games').json['games']}
        for app_id, status in ((1, 'Nicht gespielt'), (3, 'Abgebrochen')):
            self.assertEqual(self.api(f"/api/games/{originals[app_id]['id']}", {
                'version': originals[app_id]['version'], 'status': status,
            }, method='PUT').status_code, 200)

        library = {1: {'title': 'Bestand 1', 'minutes': 15},
                   2: {'title': 'Bestand 2', 'minutes': 0},
                   3: {'title': 'Bestand 3', 'minutes': None},
                   4: {'title': 'Neu gespielt', 'minutes': 1},
                   5: {'title': 'Neu ungespielt', 'minutes': 0},
                   6: {'title': 'Neu ohne Zeit', 'minutes': None}}
        matches = {app_id: {'igdb_id': app_id} for app_id in (1, 2, 3)}
        preview = self.preview(library, matches)
        expected = {1: 'Gespielt', 2: 'Nicht gespielt', 3: None, 4: 'Gespielt', 5: 'Nicht gespielt', 6: None}
        self.assertEqual({game['app_id']: game['new_status'] for game in preview['games']}, expected)
        self.assertEqual(self.import_games(preview, *library).json, {'imported': 6})
        games = {game['title']: game for game in self.client.get('/api/games').json['games']}
        self.assertEqual(
            {title: (game['status'], game['playtime_minutes'], game['version']) for title, game in games.items()},
            {'Bestand 1': ('Gespielt', 15, 3), 'Bestand 2': ('Nicht gespielt', 0, 2),
             'Bestand 3': ('Abgebrochen', 10, 2), 'Neu gespielt': ('Gespielt', 1, 1),
             'Neu ungespielt': ('Nicht gespielt', 0, 1), 'Neu ohne Zeit': ('Nicht gespielt', None, 1)},
        )

    def test_conflict_rolls_back_whole_batch_and_preview_is_private(self):
        self.link()
        self.api('/api/games', {'title': 'Alt', 'igdb_id': 9, 'copies': [], 'status': 'Gespielt', 'playtime_minutes': 5})
        game, = self.client.get('/api/games').json['games']
        preview = self.preview({1: {'title': 'A neu', 'minutes': 30}, 2: {'title': 'Z alt', 'minutes': 10}},
                               {2: {'igdb_id': 9}})
        self.assertEqual(self.import_games(preview, 1, client=self.register('Bob')).status_code, 409)
        self.assertEqual(self.import_games(preview, 1, 999).status_code, 400)
        self.assertEqual(self.client.post('/api/steam/preview', json={}).status_code, 400)
        result = self.api('/api/games/' + str(game['id']), {'version': 1, 'playtime_minutes': 50}, method='PUT')
        self.assertEqual(result.status_code, 200)
        self.assertEqual(self.import_games(preview, 1, 2).status_code, 409)
        game, = self.client.get('/api/games').json['games']
        self.assertEqual(game['playtime_minutes'], 50)
        self.assertEqual(game['copies'], [])

    def test_unlink_invalidates_preview_but_preserves_imported_title(self):
        self.link()
        library = {1: {'title': 'Steam-Spiel', 'minutes': 20}}
        preview = self.preview(library, {})
        self.assertEqual(self.import_games(preview, 1).status_code, 200)
        preview = self.preview(library, {})
        self.assertEqual(self.api('/api/steam', {}, method='DELETE').status_code, 200)
        self.assertIsNone(self.client.get('/api/steam').json['account'])
        self.assertEqual(self.import_games(preview, 1).status_code, 409)
        self.assertEqual(self.client.get('/api/games').json['games'][0]['playtime_minutes'], 20)
        self.link()
        preview = self.preview(library, {})
        self.assertEqual(self.import_games(preview, 1).status_code, 200)
        self.assertEqual(len(self.client.get('/api/games').json['games']), 1)

    def test_steam_response_preserves_zero_and_distinguishes_private(self):
        from files.steam import SteamError, fetch_library

        with self.app.test_request_context(), patch('files.steam.requests.get') as request:
            response = request.return_value
            response.status_code = 200
            response.json.return_value = {'response': {}}
            with self.assertRaises(SteamError) as error:
                fetch_library(STEAM_ID)
            self.assertEqual(error.exception.status, 403)
            response.json.return_value = {'response': {'game_count': 0}}
            self.assertEqual(fetch_library(STEAM_ID), {})
            response.json.return_value = {'response': {'games': [
                {'appid': 1, 'name': 'Free', 'playtime_forever': 0}, {'appid': 2, 'name': 'Hidden'},
            ]}}
            self.assertEqual({key: value['minutes'] for key, value in fetch_library(STEAM_ID).items()}, {1: 0, 2: None})
            self.assertEqual(request.call_args.kwargs['headers']['x-webapi-key'], KEY)
            self.assertNotIn('key', request.call_args.kwargs['params'])

    def test_additive_schema_leaves_existing_games_and_accounts_intact(self):
        from sqlalchemy import inspect
        from files.app import create_app
        from files.models import SteamAccount, SteamGame, SteamImportPreview, SteamLinkAttempt

        self.api('/api/games', {'title': 'Bestand', 'copies': [], 'status': 'Gespielt', 'playtime_minutes': 12})
        before = self.client.get('/api/games').json
        with self.app.app_context():
            for model in (SteamImportPreview, SteamGame, SteamLinkAttempt, SteamAccount):
                model.__table__.drop(self.db.engine)
            database = self.db.engine.url.database
        with patch.dict(os.environ, {'DATABASE_PATH': database, 'SECRET_KEY': 'steam-tests'}):
            updated = create_app()
            repeated = create_app()
        with repeated.app_context():
            self.db.engine.dispose()
        with updated.app_context():
            tables = set(inspect(self.db.engine).get_table_names())
            self.assertTrue({'steam_account', 'steam_game', 'steam_import_preview', 'steam_link_attempt'} <= tables)
            self.db.engine.dispose()
        self.assertEqual(self.client.get('/api/games').json, before)
