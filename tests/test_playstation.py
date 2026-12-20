import os
import tempfile
import unittest
from base64 import b64encode
from io import BytesIO
from time import time
from unittest.mock import Mock, patch

from PIL import Image


CODE = 'n' * 64
ACCESS = 'fake-psn-access-token'
ACCOUNT = '12345'
REFRESH = '/api/playstation/trophies/refresh'
PSN_COVER = 'https://image.api.playstation.com/vulcan/ap/rnd/cover.jpg'
IGDB_COVER = 'https://images.igdb.com/igdb/image/upload/t_cover_big/co1234.jpg'
HORIZON = {'platform': 'PS5', 'title_id': 'PPSA12345', 'title': 'Horizon Forbidden West', 'concept': '1'}
RATCHET = {'platform': 'PS5', 'title_id': 'PPSA23456', 'title': 'Ratchet & Clank: Rift Apart', 'concept': '2'}
BATMAN = {'platform': 'PS4', 'title_id': 'CUSA00133', 'title': 'BATMAN™: ARKHAM KNIGHT',
          'concept': '200472', 'cover_url': PSN_COVER}
BATMAN_IGDB = {'id': 5503, 'name': 'Batman: Arkham Knight', 'first_release_date': 1435017600,
               'url': 'https://www.igdb.com/games/batman-arkham-knight', 'cover': {'image_id': 'co1234'},
               'platforms': [{'id': 48, 'name': 'PlayStation 4'}, {'id': 49, 'name': 'Xbox One'}],
               'involved_companies': [{'developer': True, 'company': {'name': 'Rocksteady Studios'}},
                                      {'publisher': True, 'company': {'name': 'Warner Bros. Games'}}],
               'game_engines': [{'name': 'Unreal Engine 3'}],
               'genres': [{'name': 'Adventure'}], 'themes': [{'name': 'Action'}],
               'age_ratings': [{'organization': {'name': 'USK'}, 'rating_category': {'rating': '16'}}]}
HORIZON_TROPHY = {'id': 'NPWR12345_00', 'title': HORIZON['title'], 'platform': 'PS5', 'progress': 43,
                  'earned': {'platinum': 0, 'gold': 0, 'silver': 3, 'bronze': 21}, 'total': 59}
GHOST_TROPHY = {**HORIZON_TROPHY, 'id': 'NPWR34567_00', 'title': 'Ghost of Tsushima', 'platform': 'PS4'}


class PlayStationImportTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        with patch.dict(os.environ, {'SECRET_KEY': 'playstation-tests-only',
                                     'DATABASE_PATH': f'{directory.name}/test.db',
                                     'PLAYSTATION_CLIENT_ID': 'fake-client',
                                     'PLAYSTATION_CLIENT_SECRET': 'fake-client-secret'}):
            from files.app import create_app
            from files.extensions import db

            self.db = db
            self.app = create_app()
        self.app.config['TESTING'] = True
        self.addCleanup(self.dispose)
        self.register('Admin')
        self.client = self.register('Alice')

    def dispose(self):
        with self.app.app_context():
            self.db.engine.dispose()

    def register(self, username):
        client = self.app.test_client()
        response = client.post('/register', data={'username': username, 'password': 'password1',
                               'password_confirm': 'password1', 'csrf_token': client.get('/api/session').json['csrf_token']})
        self.assertEqual(response.status_code, 302)
        return client

    def api(self, path, body, method='POST', client=None, base='http://localhost'):
        client = client or self.client
        token = client.get('/api/session', base_url=base).json['csrf_token']
        headers = {'X-CSRFToken': token, 'Referer': base + '/'}
        return client.open(path, method=method, json=body, headers=headers, base_url=base)

    def add_game(self, title, platform, *, igdb_id=None, minutes=None):
        payload = {'title': title, 'igdb_id': igdb_id, 'copies': [
            {'platform': platform, 'format': 'Physisch' if platform == 'PlayStation 4' else 'Digital', 'edition': ''}]}
        if minutes is not None:
            payload.update(status='Gespielt', playtime_minutes=minutes)
        response = self.api('/api/games', payload)
        self.assertEqual(response.status_code, 201, response.json)
        return next(game for game in self.collection() if game['title'] == title)

    def collection(self):
        return self.client.get('/api/games').json['games']

    def preview(self, library=(HORIZON, RATCHET), trophies=(HORIZON_TROPHY, GHOST_TROPHY), *, matches=None, igdb=False):
        from files.playstation import PlayStationClient

        psn = Mock(spec=PlayStationClient)
        psn.token = ACCESS
        psn.profile.return_value = (ACCOUNT, 'PSN-Testprofil')
        psn.library.return_value = (library, 1)
        psn.history.return_value = {
            ('PS5', 'PPSA12345'): {'title': HORIZON['title'], 'minutes': 120, 'played': True},
            ('PS5', 'PPSA23456'): {'title': RATCHET['title'], 'minutes': 55, 'played': True},
        }
        psn.trophies.return_value = trophies
        if matches is None:
            matches = {('PS5', HORIZON['title_id']): {'igdb_id': 441}}
        with patch('files.playstation_import.authenticate', return_value=(psn, int(time()) + 600)):
            if igdb:
                response = self.api('/api/playstation/preview', {'npsso': CODE})
            else:
                with patch('files.playstation_import.find_igdb_games', return_value=matches):
                    response = self.api('/api/playstation/preview', {'npsso': CODE})
        self.assertEqual(response.status_code, 200, response.json)
        self.assertNotIn(ACCESS, response.get_data(as_text=True))
        return response.json

    def apply(self, preview, selected=None, replace=(), client=None):
        if selected is None:
            selected = [game['id'] for game in preview['games']]
        return self.api('/api/playstation/import', {'preview_id': preview['preview_id'],
                        'selected': list(selected), 'replace': list(replace)}, client=client)

    def test_import_adds_playstation_to_steam_title_and_keeps_time_by_default(self):
        self.add_game(HORIZON['title'], 'Steam', igdb_id=441, minutes=30)
        self.add_game('Ghost of Tsushima', 'PlayStation 4', minutes=10)
        preview = self.preview()
        self.assertEqual(preview['skipped'], 1)
        preview_games = {game['title']: game for game in preview['games']}
        self.assertEqual(preview_games[HORIZON['title']]['previous_minutes'], 30)
        self.assertEqual(preview_games[HORIZON['title']]['minutes'], 120)
        self.assertTrue(preview_games['Ghost of Tsushima']['refresh_trophies'])
        self.assertIsNone(preview_games['Ghost of Tsushima']['minutes'])
        response = self.apply(preview)
        self.assertEqual(response.json, {'imported': 3})
        self.assertEqual(self.apply(preview).json, {'imported': 3})
        games = {game['title']: game for game in self.collection()}
        horizon = games[HORIZON['title']]
        self.assertEqual([(copy['platform'], copy['format']) for copy in horizon['copies']],
                         [('Steam', 'Digital'), ('PlayStation 5', 'Digital')])
        self.assertEqual(horizon['playtime_minutes'], 30)
        self.assertEqual(horizon['playstation'][0]['minutes'], 120)
        self.assertEqual(games['Ghost of Tsushima']['copies'][0]['format'], 'Physisch')
        self.assertEqual(games['Ghost of Tsushima']['playtime_minutes'], 10)
        self.assertEqual(games['Ghost of Tsushima']['playstation'][0]['trophies'][0]['progress'], 43)
        self.assertEqual(games[RATCHET['title']]['playtime_minutes'], 55)
        self.assertEqual(games[RATCHET['title']]['status'], 'Gespielt')
        with self.app.app_context():
            from files.models import Game, PlayStationImportPreview
            self.assertNotIn(ACCESS.encode(), self.db.session.get(PlayStationImportPreview, preview['preview_id']).access)
            self.assertNotIn('playstation', self.db.session.get(Game, horizon['id']).to_dict(include_playtime=False))

    def test_import_uses_playstation_cover_only_when_igdb_cover_is_missing(self):
        library = ({**HORIZON, 'cover_url': PSN_COVER}, {**RATCHET, 'cover_url': PSN_COVER})
        preview = self.preview(library, matches={('PS5', HORIZON['title_id']): {
            'igdb_id': 441, 'cover_url': IGDB_COVER,
        }})
        self.assertEqual(self.apply(preview).status_code, 200)
        games = {game['title']: game for game in self.collection()}
        self.assertEqual(games[HORIZON['title']]['cover_url'], IGDB_COVER)
        ratchet = games[RATCHET['title']]
        self.assertEqual(ratchet['cover_url'], PSN_COVER)
        self.assertIn(f'src="{PSN_COVER}"', self.client.get('/').get_data(as_text=True))
        update = self.api(f"/api/games/{ratchet['id']}", {
            'version': ratchet['version'], 'rating': 9, 'cover_url': PSN_COVER,
        }, 'PUT')
        self.assertEqual(update.status_code, 200, update.json)

    def test_reimport_finds_uppercase_igdb_title_and_fills_missing_fields(self):
        library = ({**BATMAN, 'concept': None},)
        self.assertEqual(self.apply(self.preview(library, trophies=(), matches={})).status_code, 200)
        game = self.collection()[0]
        self.assertIsNone(game['igdb_id'])
        self.assertIsNone(game['release_date'])
        response = self.api(f"/api/games/{game['id']}", {
            'version': game['version'], 'title': 'Mein Batman', 'publisher': 'Eigene Angabe',
            'rating': 9, 'status': 'Gespielt', 'playtime_minutes': 45,
        }, 'PUT')
        self.assertEqual(response.status_code, 200, response.json)
        before = self.collection()[0]

        result = Mock(status_code=200)
        result.json.return_value = [BATMAN_IGDB]
        with (
            patch.dict(self.app.config, {'TWITCH_CLIENT_ID': 'client', 'TWITCH_CLIENT_SECRET': 'secret'}),
            patch('files.playstation.get_igdb_credentials', return_value={'client_id': 'client', 'access_token': 'token'}),
            patch('files.playstation.requests.post', return_value=result) as upstream,
        ):
            preview = self.preview(library, trophies=(), igdb=True)
        self.assertEqual(preview['warnings'], [])
        self.assertIn(b'name ~ "BATMAN: ARKHAM KNIGHT"', upstream.call_args.kwargs['data'])
        row, = preview['games']
        self.assertTrue(row['add_metadata'])
        self.assertTrue(row['igdb_match'])
        self.assertFalse(row['add_cover'])
        self.assertEqual(row['add_platforms'], [])
        self.assertEqual(self.collection(), [before])
        self.assertEqual(self.apply(preview).json, {'imported': 1})
        repaired, = self.collection()
        self.assertEqual(repaired['genres'], ['Adventure'])
        self.assertEqual(repaired['themes'], ['Action'])
        self.assertEqual(repaired['version'], before['version'] + 1)
        for field in ('id', 'copies', 'title', 'publisher', 'rating', 'status', 'playtime_minutes', 'cover_url'):
            self.assertEqual(repaired[field], before[field], field)
        self.assertEqual({field: repaired[field] for field in (
            'igdb_id', 'igdb_url', 'release_date', 'developer', 'game_engine', 'available_platforms', 'age_rating',
        )}, {
            'igdb_id': 5503, 'igdb_url': BATMAN_IGDB['url'], 'release_date': '2015',
            'developer': 'Rocksteady Studios', 'game_engine': 'Unreal Engine 3',
            'available_platforms': 'PlayStation 4, Xbox One', 'age_rating': 'USK 16',
        })

    def test_new_import_uses_store_concept_and_keeps_good_results_if_name_lookup_fails(self):
        library = ({**BATMAN, 'title': 'Abweichender Store-Titel'}, RATCHET)
        external = Mock(status_code=200)
        external.json.return_value = [{'uid': BATMAN['concept'], 'game': BATMAN_IGDB}]
        broken = Mock(status_code=503)
        with (
            patch.dict(self.app.config, {'TWITCH_CLIENT_ID': 'client', 'TWITCH_CLIENT_SECRET': 'secret'}),
            patch('files.playstation.get_igdb_credentials', return_value={'client_id': 'client', 'access_token': 'token'}),
            patch('files.playstation.requests.post', side_effect=[external, broken]) as upstream,
        ):
            preview = self.preview(library, trophies=(), igdb=True)
        external_call, name_call = upstream.call_args_list
        self.assertIn(b'external_game_source = 36 & uid = ("2","200472")', external_call.kwargs['data'])
        self.assertIn(b'Ratchet & Clank: Rift Apart', name_call.kwargs['data'])
        self.assertNotIn(b'Abweichender Store-Titel', name_call.kwargs['data'])
        self.assertEqual(len(preview['warnings']), 1)
        self.assertIn('IGDB-Spieldaten', preview['warnings'][0])
        self.assertEqual(self.apply(preview).json, {'imported': 2})
        games = {game['title']: game for game in self.collection()}
        self.assertEqual(games[library[0]['title']]['igdb_id'], 5503)
        self.assertEqual(games[library[0]['title']]['release_date'], '2015')
        self.assertEqual(games[library[0]['title']]['cover_url'], IGDB_COVER)
        self.assertIsNone(games[RATCHET['title']]['igdb_id'])

    def test_reimport_preserves_separate_entry_when_igdb_id_is_already_linked(self):
        self.assertEqual(self.apply(self.preview((BATMAN,), trophies=(), matches={})).status_code, 200)
        imported = self.collection()[0]
        other = self.add_game('Batman', 'Steam', igdb_id=5503)
        preview = self.preview((BATMAN,), trophies=(), matches={('PS4', BATMAN['title_id']): {'igdb_id': 5503}})
        self.assertFalse(preview['games'][0]['add_metadata'])
        self.assertEqual(self.apply(preview).json, {'imported': 1})
        games = {game['id']: game for game in self.collection()}
        self.assertEqual(set(games), {imported['id'], other['id']})
        self.assertIsNone(games[imported['id']]['igdb_id'])
        self.assertEqual(games[other['id']], other)

    def test_reimport_blocks_a_link_claimed_elsewhere_since_preview(self):
        self.assertEqual(self.apply(self.preview((BATMAN,), trophies=(), matches={})).status_code, 200)
        original = self.collection()[0]
        preview = self.preview((BATMAN,), trophies=(), matches={('PS4', BATMAN['title_id']): {'igdb_id': 5503}})
        self.assertTrue(preview['games'][0]['add_metadata'])
        self.add_game('Batman', 'Steam', igdb_id=5503)
        self.assertEqual(self.apply(preview).status_code, 409)
        self.assertEqual(next(game for game in self.collection() if game['id'] == original['id']), original)

    def test_reimport_groups_new_platform_with_existing_source_for_same_igdb_title(self):
        ps4 = {**HORIZON, 'platform': 'PS4', 'title_id': 'CUSA12345'}
        ps5 = {**HORIZON, 'title': 'Horizon Forbidden West - PS5'}
        self.assertEqual(self.apply(self.preview((ps4,), trophies=(), matches={})).status_code, 200)
        original = self.collection()[0]
        external = Mock(status_code=200)
        external.json.return_value = []
        names = Mock(status_code=200)
        names.json.return_value = [{'id': 441, 'name': HORIZON['title'], 'platforms': [{'id': 48}, {'id': 167}]}]
        with (
            patch.dict(self.app.config, {'TWITCH_CLIENT_ID': 'client', 'TWITCH_CLIENT_SECRET': 'secret'}),
            patch('files.playstation.get_igdb_credentials', return_value={'client_id': 'client', 'access_token': 'token'}),
            patch('files.playstation.requests.post', side_effect=[external, names]),
        ):
            preview = self.preview((ps5, ps4), trophies=(), igdb=True)
        row, = preview['games']
        self.assertTrue(row['add_metadata'])
        self.assertEqual(row['add_platforms'], ['PlayStation 5'])
        self.assertEqual(self.apply(preview).json, {'imported': 1})
        repaired, = self.collection()
        self.assertEqual(repaired['id'], original['id'])
        self.assertEqual(repaired['igdb_id'], 441)
        self.assertEqual([copy['platform'] for copy in repaired['copies']], ['PlayStation 4', 'PlayStation 5'])

    def test_reimport_fills_missing_cover_on_same_game_and_preserves_existing_covers(self):
        self.assertEqual(self.apply(self.preview()).status_code, 200)
        original = {game['title']: game for game in self.collection()}
        ratchet = original[RATCHET['title']]
        update = self.api(f"/api/games/{ratchet['id']}", {
            'version': ratchet['version'], 'cover_url': IGDB_COVER,
        }, 'PUT')
        self.assertEqual(update.status_code, 200, update.json)
        horizon = original[HORIZON['title']]
        buffer = BytesIO()
        Image.new('RGB', (32, 32), 'red').save(buffer, format='JPEG')
        update = self.api(f"/api/games/{horizon['id']}", {
            'version': horizon['version'], 'custom_cover': b64encode(buffer.getvalue()).decode(),
            'playtime_minutes': 30,
        }, 'PUT')
        self.assertEqual(update.status_code, 200, update.json)
        custom_cover = next(game['custom_cover_url'] for game in self.collection() if game['id'] == horizon['id'])
        library = ({**HORIZON, 'cover_url': PSN_COVER}, {**RATCHET, 'cover_url': PSN_COVER})
        preview = self.preview(library)
        previews = {game['title']: game for game in preview['games']}
        self.assertTrue(previews[HORIZON['title']]['add_cover'])
        self.assertFalse(previews[RATCHET['title']]['add_cover'])
        self.assertEqual(self.apply(preview).status_code, 200)
        games = {game['title']: game for game in self.collection()}
        self.assertEqual(games.keys(), original.keys())
        self.assertEqual(games[HORIZON['title']]['id'], horizon['id'])
        self.assertEqual(games[HORIZON['title']]['copies'], horizon['copies'])
        self.assertEqual(games[HORIZON['title']]['cover_url'], PSN_COVER)
        self.assertEqual(games[HORIZON['title']]['custom_cover_url'], custom_cover)
        self.assertEqual(games[HORIZON['title']]['playtime_minutes'], 30)
        self.assertEqual(games[RATCHET['title']]['cover_url'], IGDB_COVER)

    def test_explicit_replacement_version_conflict_and_replay_selection(self):
        game = self.add_game(HORIZON['title'], 'Steam', igdb_id=441, minutes=30)
        preview = self.preview()
        horizon = next(row for row in preview['games'] if row['title'] == HORIZON['title'])
        other = next(row for row in preview['games'] if row['title'] == RATCHET['title'])
        response = self.apply(preview, [horizon['id']], [other['id']])
        self.assertEqual(response.status_code, 400)
        response = self.api(f"/api/games/{game['id']}", {'version': game['version'], 'rating': 9}, 'PUT')
        self.assertEqual(response.status_code, 200, response.json)
        self.assertEqual(self.apply(preview).status_code, 409)
        self.assertEqual(len(self.collection()), 1)
        preview = self.preview(library=(HORIZON,))
        self.assertEqual(self.apply(preview, replace=[preview['games'][0]['id']]).json, {'imported': 1})
        updated = self.collection()[0]
        self.assertEqual(updated['rating'], 9)
        self.assertEqual(updated['playtime_minutes'], 120)
        self.assertEqual(self.apply(preview).status_code, 409)

    def test_trophies_require_same_owner_and_platform_and_are_cached(self):
        second = self.register('Bob')
        preview = self.preview(library=(HORIZON,))
        self.assertEqual(self.apply(preview, client=second).status_code, 409)
        self.assertEqual(self.apply(preview).status_code, 200)
        game = self.collection()[0]
        path = f"/api/playstation/games/{game['id']}/trophies/PS5/NPWR12345_00"
        self.assertEqual(second.get(path).status_code, 404)
        with patch('files.playstation.PlayStationClient.trophy_details', return_value=[{'id': 1}]) as upstream:
            self.assertEqual(self.client.get(path).json, {'trophies': [{'id': 1}]})
            self.assertEqual(self.client.get(path).json, {'trophies': [{'id': 1}]})
        upstream.assert_called_once_with('NPWR12345_00', 'PS5')
        self.assertEqual(self.api(f"/api/games/{game['id']}", {'version': game['version'], 'copies': []}, 'PUT').status_code, 200)
        self.assertNotIn('playstation', self.collection()[0])
        self.assertEqual(self.client.get(path).status_code, 404)

    def test_trophy_refresh_updates_only_existing_compatible_copies(self):
        from files.models import PlayStationImportPreview
        from files.playstation import PlayStationClient

        ghost = self.add_game('Ghost of Tsushima', 'PlayStation 4', minutes=10)
        ratchet = self.add_game(RATCHET['title'], 'Steam', minutes=20)
        self.add_game(HORIZON['title'], 'Steam', igdb_id=441, minutes=30)
        original_preview = self.preview(library=(HORIZON,), trophies=(HORIZON_TROPHY,))
        self.assertEqual(self.apply(original_preview).status_code, 200)
        horizon = next(game for game in self.collection() if game['title'] == HORIZON['title'])
        other = self.register('Bob')
        self.assertEqual(self.api('/api/games', {'title': 'Ghost of Tsushima', 'copies': [
            {'platform': 'PlayStation 4', 'format': 'Physisch', 'edition': ''}]}, client=other).status_code, 201)
        self.assertEqual(self.api(REFRESH, {}, client=other).status_code, 428)
        self.assertEqual(self.client.post(REFRESH, json={}).status_code, 400)
        self.assertEqual(self.api(REFRESH, {'npsso': None}).status_code, 400)
        newer = {**HORIZON_TROPHY, 'title': 'Horizon (abweichender PSN-Name)', 'progress': 49,
                 'earned': {**HORIZON_TROPHY['earned'], 'bronze': 24}}
        hidden_by_ownership = {**newer, 'id': 'NPWR23456_00', 'title': RATCHET['title']}
        path = f"/api/playstation/games/{horizon['id']}/trophies/PS5/NPWR12345_00"
        with patch.object(PlayStationClient, 'trophy_details', return_value=[{'id': 1}]):
            self.assertEqual(self.client.get(path).json, {'trophies': [{'id': 1}]})
        stale = self.preview(library=(HORIZON,), trophies=(HORIZON_TROPHY,))
        with (
            patch.object(PlayStationClient, 'trophies', return_value=[newer, GHOST_TROPHY, hidden_by_ownership]),
            patch.object(PlayStationClient, 'library') as library,
            patch.object(PlayStationClient, 'history') as history,
        ):
            updated = self.api(REFRESH, {})
            self.assertEqual(updated.status_code, 200, updated.json)
            self.assertEqual(updated.json, {'checked': 2, 'matched': 2, 'updated': 2, 'changed_during_refresh': 0})
            self.assertEqual(self.api(REFRESH, {}).json['updated'], 0)
            library.assert_not_called()
            history.assert_not_called()
        self.assertEqual(self.apply(stale).status_code, 409)
        games = {game['id']: game for game in self.collection()}
        self.assertEqual(set(games), {ghost['id'], ratchet['id'], horizon['id']})
        for game in (ghost, ratchet, horizon):
            self.assertEqual({key: value for key, value in games[game['id']].items() if key != 'playstation'},
                             {key: value for key, value in game.items() if key != 'playstation'})
        self.assertEqual(games[horizon['id']]['playstation'][0]['minutes'], 120)
        self.assertEqual(games[horizon['id']]['playstation'][0]['trophies'][0]['progress'], 49)
        self.assertIsNone(games[ghost['id']]['playstation'][0]['minutes'])
        self.assertEqual(games[ghost['id']]['playstation'][0]['trophies'][0]['progress'], 43)
        self.assertNotIn('playstation', games[ratchet['id']])
        self.assertNotIn('playstation', other.get('/api/games').json['games'][0])
        with self.app.app_context():
            self.assertEqual(self.db.session.query(PlayStationImportPreview).count(), 2)
        with patch.object(PlayStationClient, 'trophy_details', return_value=[{'id': 2}]) as upstream:
            self.assertEqual(self.client.get(path).json, {'trophies': [{'id': 2}]})
            upstream.assert_called_once_with('NPWR12345_00', 'PS5')

    def test_trophy_refresh_with_code_retains_only_a_short_lived_private_access(self):
        from files.models import PlayStationImportPreview, PlayStationTrophyAccess
        from files.playstation import PlayStationClient, PlayStationError

        self.assertEqual(self.api(REFRESH, {}).json['checked'], 0)
        ghost = self.add_game('Ghost of Tsushima', 'PlayStation 4', minutes=10)
        self.assertEqual(self.api(REFRESH, {}).status_code, 428)
        psn = Mock(spec=PlayStationClient)
        psn.token = ACCESS
        psn.account_id.return_value = ACCOUNT
        psn.trophies.return_value = [GHOST_TROPHY]
        with patch('files.playstation_import.authenticate', return_value=(psn, int(time()) + 600)) as authenticate:
            response = self.api(REFRESH, {'npsso': CODE})
        self.assertEqual(response.status_code, 200, response.json)
        self.assertEqual(response.json['updated'], 1)
        authenticate.assert_called_once_with(CODE)
        psn.library.assert_not_called()
        psn.history.assert_not_called()
        with self.app.app_context():
            self.assertEqual(self.db.session.query(PlayStationImportPreview).count(), 0)
            access = self.db.session.query(PlayStationTrophyAccess).one()
            self.assertEqual(access.account, ACCOUNT)
            self.assertNotIn(ACCESS.encode(), access.access)
            self.assertNotIn(CODE.encode(), access.access)
        with patch.object(PlayStationClient, 'trophy_details', return_value=[{'id': 1}]):
            path = f"/api/playstation/games/{ghost['id']}/trophies/PS4/NPWR34567_00"
            self.assertEqual(self.client.get(path).json, {'trophies': [{'id': 1}]})
        with patch.object(PlayStationClient, 'trophies', side_effect=PlayStationError('Expired', 403)):
            self.assertEqual(self.api(REFRESH, {}).status_code, 428)
        original = self.collection()
        psn.account_id.return_value = '98765'
        with patch('files.playstation_import.authenticate', return_value=(psn, int(time()) + 650)):
            self.assertEqual(self.api(REFRESH, {'npsso': CODE}).json['matched'], 0)
        self.assertEqual(self.collection(), original)

    def test_no_csrf_no_credentials_and_no_cleartext_remote(self):
        available = self.client.get('/').get_data(as_text=True)
        self.assertIn('id="openPlayStationImport" class="secondary-action">', available)
        self.assertIn('id="playstationImportModal"', available)
        self.assertEqual(self.client.post('/api/playstation/preview', json={'npsso': CODE}).status_code, 400)
        self.assertEqual(self.api('/api/playstation/preview', {'npsso': 'bad'}).status_code, 400)
        external = 'http://library.example.test'
        other = self.app.test_client()
        token = other.get('/api/session', base_url=external).json['csrf_token']
        other.post('/register', base_url=external, data={'username': 'Bob', 'password': 'password1',
                   'password_confirm': 'password1', 'csrf_token': token})
        insecure = other.get('/', base_url=external).get_data(as_text=True)
        self.assertIn('id="openPlayStationImport" class="secondary-action" disabled', insecure)
        self.assertIn('Öffne Games Collection über HTTPS', insecure)
        self.assertNotIn('id="playstationImportModal"', insecure)
        with patch('files.playstation_import.authenticate') as authenticate:
            self.assertEqual(self.api('/api/playstation/preview', {'npsso': CODE}, client=other, base=external).status_code, 403)
            authenticate.assert_not_called()
        self.app.config['PLAYSTATION_CLIENT_SECRET'] = ''
        unconfigured = self.client.get('/').get_data(as_text=True)
        self.assertIn('id="openPlayStationImport" class="secondary-action" disabled', unconfigured)
        self.assertIn('id="refreshPlayStationTrophies" class="secondary-action" disabled', unconfigured)
        self.assertIn('Die PlayStation-Anbindung ist auf diesem Server noch nicht eingerichtet.', unconfigured)
        self.assertNotIn('id="playstationImportModal"', unconfigured)
        self.assertFalse(self.client.get('/api/session').json['capabilities']['playstation_import'])
        self.assertEqual(self.api('/api/playstation/preview', {'npsso': CODE}).status_code, 503)

    def test_android_session_reports_the_playstation_blocker(self):
        direct = 'https://library.example.test'
        proxied = 'http://library.example.test'
        forwarded = {'X-Forwarded-Proto': 'https'}
        peer = {'REMOTE_ADDR': '10.89.0.2'}
        for secure_cookie, base_url, headers, blocker in (
            (False, direct, {}, None),
            (False, proxied, forwarded, 'connection'),
            (True, proxied, {}, 'connection'),
            (True, proxied, forwarded, None),
        ):
            with self.subTest(secure_cookie=secure_cookie, base_url=base_url, headers=headers):
                self.app.config['SESSION_COOKIE_SECURE'] = secure_cookie
                data = self.client.get('/api/session', base_url=base_url, headers=headers, environ_overrides=peer).json
                self.assertEqual(data['playstation_import_blocker'], blocker)
                self.assertEqual(data['capabilities']['playstation_import'], blocker is None)
                self.assertEqual(data['capabilities']['playstation_trophy_refresh'], blocker is None)
        self.app.config['PLAYSTATION_CLIENT_SECRET'] = ''
        data = self.client.get('/api/session', base_url=direct).json
        self.assertEqual(data['playstation_import_blocker'], 'configuration')
        self.assertFalse(data['capabilities']['playstation_import'])

    def test_upstream_purchase_filter_and_paginated_trophy_shape(self):
        from files.playstation import PlayStationClient, play_minutes

        client = PlayStationClient(ACCESS)
        purchase = {'isActive': True, 'membership': 'NONE', 'platform': 'PS5', 'titleId': 'PPSA12345_00',
                    'name': HORIZON['title'], 'conceptId': '1', 'entitlementId': 'l-1'}
        with patch.object(client, 'get', return_value={'data': {'purchasedTitlesRetrieve': {'games': [
                {**purchase, 'image': {'url': PSN_COVER}}, purchase,
                {**purchase, 'membership': 'PS_PLUS', 'titleId': 'PPSA23456_00'},
                {**purchase, 'membership': None, 'titleId': 'PPSA34567_00'}]}}}):
            self.assertEqual(client.library(), ([{**HORIZON, 'cover_url': PSN_COVER}], 2))
        for image in (None, 'invalid', {'url': 'https://example.com/cover.jpg'},
                      {'url': PSN_COVER.replace('https:', 'http:')}, {'url': PSN_COVER + '?' + 'a' * 500}):
            with self.subTest(image=image), patch.object(client, 'get', return_value={
                'data': {'purchasedTitlesRetrieve': {'games': [{**purchase, 'image': image}]}},
            }):
                self.assertEqual(client.library(), ([{**HORIZON, 'cover_url': None}], 0))
        trophy = {'npCommunicationId': 'NPWR12345_00', 'npServiceName': 'trophy2',
                  'trophyTitleName': HORIZON['title'], 'trophyTitlePlatform': 'PS5', 'progress': 43,
                  'earnedTrophies': HORIZON_TROPHY['earned'],
                  'definedTrophies': {'platinum': 1, 'gold': 2, 'silver': 10, 'bronze': 46}}
        with patch.object(client, 'get', side_effect=[
                {'trophyTitles': [trophy], 'totalItemCount': 2, 'nextOffset': 1},
                {'trophyTitles': [{**trophy, 'npCommunicationId': 'NPWR23456_00'}], 'totalItemCount': 2}]):
            self.assertEqual(client.trophies(), [HORIZON_TROPHY, {**HORIZON_TROPHY, 'id': 'NPWR23456_00'}])
        self.assertEqual(play_minutes('P1DT2H3M49S'), 1563)
        self.assertEqual(play_minutes('PT0S'), 0)
        self.assertIsNone(play_minutes('PT'))

    def test_graphql_library_header_and_profile_account_id(self):
        from files.playstation import LIBRARY_URL, PROFILE_URL, TROPHY_URL, PlayStationClient

        def fake_get(url, *, headers, allow_redirects, **options):
            self.assertFalse(allow_redirects)
            self.assertEqual(headers['Authorization'], 'Bearer ' + ACCESS)
            if url == LIBRARY_URL:
                self.assertEqual(headers['Apollo-Require-Preflight'], 'true')
                self.assertEqual(options['params']['operationName'], 'getPurchasedGameList')
                payload = {'data': {'purchasedTitlesRetrieve': {'games': []}}}
            else:
                self.assertNotIn('Apollo-Require-Preflight', headers)
                self.assertIn(url, [TROPHY_URL + '/users/me/trophySummary', f'{PROFILE_URL}/{ACCOUNT}/profiles'])
                payload = {'accountId': ACCOUNT} if url.startswith(TROPHY_URL) else {'onlineId': 'PSN-Testprofil'}
            return Mock(status_code=200, json=lambda: payload)

        with patch('files.playstation.requests.get', side_effect=fake_get) as request:
            client = PlayStationClient(ACCESS)
            self.assertEqual(client.profile(), (ACCOUNT, 'PSN-Testprofil'))
            self.assertEqual(client.library(), ([], 0))
            self.assertEqual(request.call_count, 3)

    def test_local_container_port_uses_socket_not_host_header(self):
        self.app.config['PLAYSTATION_LOCAL_HTTP_PORT'] = '5001'
        peer = {'REMOTE_ADDR': '10.89.0.2'}
        for port, expected in [('5000', False), ('5001', True)]:
            response = self.client.get('/api/session', base_url='http://localhost:7001',
                                       environ_overrides={**peer, 'SERVER_PORT': port})
            self.assertEqual(response.json['capabilities']['playstation_import'], expected)
        response = self.client.get('/api/session', base_url='http://other.example:7001',
                                   environ_overrides={**peer, 'SERVER_PORT': '5001'})
        self.assertFalse(response.json['capabilities']['playstation_import'])

    def test_trophy_details_hide_unearned_spoilers(self):
        from files.playstation import PlayStationClient

        client = PlayStationClient(ACCESS)
        with patch.object(client, 'get', side_effect=[
            {'trophies': [{'trophyId': 0, 'earned': False}]},
            {'trophies': [{'trophyId': 0, 'trophyType': 'gold', 'trophyHidden': True,
                          'trophyName': 'Spoiler', 'trophyDetail': 'Spoiler'}]},
        ]):
            self.assertEqual(client.trophy_details('NPWR12345_00', 'PS5'),
                             [{'id': 0, 'rank': 'gold', 'earned': False, 'hidden': True,
                               'name': 'Versteckte Trophäe', 'description': ''}])

    def test_authentication_exchanges_only_the_expected_provider_redirect(self):
        from files.playstation import APP_REDIRECT, PlayStationError, authenticate

        with self.app.app_context(), patch('files.playstation.requests.get') as get, patch('files.playstation.requests.post') as post:
            get.return_value = Mock(status_code=302, headers={'Location': 'https://other.invalid/?code=fake-code'})
            with self.assertRaises(PlayStationError):
                authenticate(CODE)
            post.assert_not_called()
            get.return_value.headers['Location'] = APP_REDIRECT + '/?code=fake-code'
            post.return_value = Mock(status_code=200, json=lambda: {'access_token': ACCESS, 'expires_in': 900})
            client, expires = authenticate(CODE)
            self.assertEqual(client.token, ACCESS)
            self.assertGreater(expires, int(time()))
            self.assertFalse(get.call_args.kwargs['allow_redirects'])
            self.assertFalse(post.call_args.kwargs['allow_redirects'])
            self.assertEqual(post.call_args.kwargs['data']['code'], 'fake-code')
