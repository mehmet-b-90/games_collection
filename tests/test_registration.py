from concurrent.futures import ThreadPoolExecutor
import os
import re
import tempfile
from threading import Barrier
from time import time
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from werkzeug.security import generate_password_hash


REGISTRATION = '/api/admin/registration'
PASSWORD = 'a private test passphrase'
SMTP_ENV = {
    'SMTP_HOST': 'smtp.example.org', 'SMTP_PORT': '', 'SMTP_SECURITY': 'starttls',
    'SMTP_USERNAME': 'gc@example.org', 'SMTP_PASSWORD': 'local test credential',
    'SMTP_FROM': 'gc@example.org', 'SMTP_ADMIN_TO': 'admin@example.org',
}


class RegistrationTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.env = {**SMTP_ENV, 'SECRET_KEY': 'registration-test-key',
                    'DATABASE_PATH': f'{directory.name}/registration.db'}
        with patch.dict(os.environ, self.env):
            from files.app import create_app
            from files.extensions import db

            self.db = db
            self.app = create_app()
        self.app.config['TESTING'] = True
        with self.app.app_context():
            self.addCleanup(self.db.engine.dispose)
        self.admin = self.app.test_client()
        self.assertEqual(self.submit(self.admin, 'Admin').location, '/admin')

    def token(self, client):
        return client.get('/api/session').json['csrf_token']

    def submit(self, client, username, path='open', invitation=None, **fields):
        data = {'username': username, 'password': PASSWORD, 'password_confirm': PASSWORD,
                'registration_path': path, 'csrf_token': self.token(client)}
        if invitation is not None:
            data['invitation'] = invitation
        return client.post('/register', data={**data, **fields})

    def action(self, method, suffix='', body=None, client=None):
        client = client or self.admin
        return client.open(REGISTRATION + suffix, method=method, json=body,
                           headers={'X-CSRFToken': self.token(client)})

    def set_mode(self, mode):
        response = self.action('PUT', body={'mode': mode})
        self.assertEqual(response.status_code, 200, response.text)

    def invite(self):
        response = self.action('POST', '/invites', {'label': 'Freund'})
        self.assertEqual(response.status_code, 201, response.text)
        return response.json

    def login_api(self, client, username):
        return client.post('/api/session', json={'username': username, 'password': PASSWORD},
                           headers={'X-CSRFToken': self.token(client)})

    def test_published_privacy_policy_requires_current_confirmation_on_all_registration_paths(self):
        def publish(markdown):
            response = self.admin.put('/api/admin/privacy', json={'enabled': True, 'markdown': markdown},
                                      headers={'X-CSRFToken': self.token(self.admin)})
            self.assertEqual(response.status_code, 200)

        def version(page):
            return re.search(r'name="privacy_version" value="([a-f0-9]{64})"', page.text).group(1)

        self.assertNotIn('authPrivacyAccepted', self.app.test_client().get('/register').text)
        for path in ('open', 'invite', 'approval'):
            with self.subTest(path=path):
                self.set_mode(path)
                publish('# Erste Fassung')
                player = self.app.test_client()
                invitation = urlsplit(self.invite()['path']).fragment if path == 'invite' else None
                form_url = '/register?weg=einladung' if invitation else '/register'
                page = player.get(form_url)
                self.assertIn('<h1>Erste Fassung</h1>', page.text)
                self.assertIn('name="privacy_accepted" value="yes" required', page.text)
                self.assertNotIn('authPrivacyAccepted', player.get('/login').text)
                old_version = version(page)
                username = f'Person-{path}'
                rejected = self.submit(player, username, path, invitation, privacy_version=old_version)
                self.assertEqual(rejected.status_code, 400)
                self.assertIn('Bitte bestätige die Datenschutzerklärung', rejected.text)

                publish('# Aktuelle Fassung')
                stale = self.submit(player, username, path, invitation,
                                    privacy_accepted='yes', privacy_version=old_version)
                self.assertEqual(stale.status_code, 409)
                self.assertIn('<h1>Aktuelle Fassung</h1>', stale.text)
                self.assertNotIn('required checked', stale.text)

                with patch('files.routes.auth.notify_registration_request'):
                    accepted = self.submit(player, username, path, invitation,
                                           privacy_accepted='yes', privacy_version=version(stale))
                self.assertEqual(accepted.status_code, 303 if path == 'approval' else 302)
                self.assertEqual(accepted.location, '/register' if path == 'approval' else '/')

    def test_invite_is_private_one_time_and_cannot_create_an_admin(self):
        self.set_mode('invite')
        invite = self.invite()
        url = urlsplit(invite['path'])
        self.assertEqual(url.query, 'weg=einladung')
        listing = self.admin.get(REGISTRATION)
        self.assertEqual(listing.json['invites'][0]['label'], 'Freund')
        self.assertNotIn(url.fragment, listing.text)
        player = self.app.test_client()
        view = player.get(f'{url.path}?{url.query}')
        self.assertIn('Einladungscode', view.text)
        self.assertEqual(view.headers['Referrer-Policy'], 'no-referrer')
        self.assertEqual(view.headers['Cache-Control'], 'no-store')
        self.assertEqual(self.submit(player, 'Alice').status_code, 403)
        self.assertEqual(self.submit(player, 'Alice', 'invite', url.fragment).location, '/')
        self.assertFalse(player.get('/api/session').json['user']['is_admin'])
        self.assertEqual(self.submit(self.app.test_client(), 'Bob', 'invite', url.fragment).status_code, 403)
        self.assertEqual(self.admin.get(REGISTRATION).json['invites'], [])

    def test_invite_revocation_expiration_and_mode_change(self):
        self.set_mode('invite')
        revoked = self.invite()
        self.assertEqual(self.action('DELETE', f"/invites/{revoked['id']}").status_code, 200)
        player = self.app.test_client()
        self.assertEqual(self.submit(player, 'Alice', 'invite', urlsplit(revoked['path']).fragment).status_code, 403)
        timed = self.invite()
        self.set_mode('approval')
        self.assertEqual(self.submit(player, 'Alice', 'invite', urlsplit(timed['path']).fragment).status_code, 403)
        self.set_mode('both')
        with patch('files.routes.auth.time', return_value=timed['expires_at']):
            self.assertEqual(self.submit(player, 'Alice', 'invite', urlsplit(timed['path']).fragment).status_code, 403)
        self.assertEqual(self.submit(player, 'Alice', 'invite', urlsplit(timed['path']).fragment).location, '/')

    def test_invite_duration_accepts_whole_days_within_bounds(self):
        self.set_mode('invite')
        now = int(time())
        with patch('files.routes.admin.time') as clock:
            clock.time.return_value = now
            default = self.invite()
            self.assertEqual(default['expires_at'], now + 7 * 86400)
            for days in (1, 30):
                with self.subTest(days=days):
                    response = self.action('POST', '/invites', {'label': 'Test', 'valid_days': days})
                    self.assertEqual(response.status_code, 201)
                    self.assertEqual(response.json['expires_at'], now + days * 86400)
            for days in (-1, 0, 31, 1.5, '7', True, None):
                with self.subTest(days=days):
                    response = self.action('POST', '/invites', {'label': 'Test', 'valid_days': days})
                    self.assertEqual(response.status_code, 400)
            self.assertEqual([invite['expires_at'] for invite in self.admin.get(REGISTRATION).json['invites']],
                             [now + days * 86400 for days in (30, 7, 1)])

    def test_concurrent_redeemers_cannot_reuse_an_invite(self):
        self.set_mode('invite')
        code = urlsplit(self.invite()['path']).fragment
        barrier = Barrier(2)

        def synchronize_hash(password):
            result = generate_password_hash(password)
            barrier.wait(timeout=10)
            return result

        def redeem(username):
            return self.submit(self.app.test_client(), username, 'invite', code).status_code

        with patch('files.routes.auth.generate_password_hash', side_effect=synchronize_hash):
            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(sorted(pool.map(redeem, ('Alice', 'Bob'))), [302, 403])

    def test_pending_user_cannot_log_in_until_approved(self):
        self.set_mode('both')
        player = self.app.test_client()
        self.assertIn('Mit Einladung registrieren', player.get('/register').text)
        with patch('files.registration.send_registration_mail', return_value=True) as send:
            response = self.submit(player, 'Alice', 'approval')
            self.assertEqual(response.status_code, 303)
            self.assertIn('Deine Anfrage wurde erfasst', player.get(response.location).text)
            self.assertIn('wurde angefragt', self.submit(self.app.test_client(), 'alice', 'approval').text)
            send.assert_called_once()
        self.assertEqual(self.login_api(player, 'Alice').status_code, 401)
        self.assertIn('Falscher Benutzername oder Passwort', player.post('/login', data={
            'username': 'Alice', 'password': PASSWORD, 'csrf_token': self.token(player),
        }).text)
        pending = self.admin.get(REGISTRATION).json['requests'][0]
        self.assertEqual(set(pending), {'id', 'username', 'mail_status', 'created_at'})
        self.assertEqual(pending['mail_status'], 'sent')
        approval = f"/requests/{pending['id']}/approve"
        self.assertEqual(self.admin.post(REGISTRATION + approval).status_code, 400)
        self.assertEqual(self.action('POST', approval).status_code, 200)
        self.assertEqual(self.action('POST', approval).status_code, 404)
        self.assertFalse(self.login_api(player, 'alice').json['user']['is_admin'])
        self.assertEqual(player.get(REGISTRATION).status_code, 403)
        self.assertEqual(self.action('PUT', body={'mode': 'open'}, client=player).status_code, 403)

    def test_mail_failure_keeps_request_and_retry_or_rejection_work(self):
        self.set_mode('approval')
        player = self.app.test_client()
        with patch('files.registration.smtplib.SMTP', side_effect=TimeoutError):
            self.assertEqual(self.submit(player, 'Alice', 'approval').status_code, 303)
        pending = self.admin.get(REGISTRATION).json['requests'][0]
        self.assertEqual(pending['mail_status'], 'failed')
        path = f"/requests/{pending['id']}"
        self.assertEqual(self.action('POST', f'{path}/notify').status_code, 409)
        with patch('files.registration.time', return_value=int(time()) + 61), \
             patch('files.registration.send_registration_mail', return_value=True) as send:
            self.assertEqual(self.action('POST', f'{path}/notify').status_code, 200)
            send.assert_called_once()
        self.assertEqual(self.action('POST', f'{path}/reject').status_code, 200)
        self.assertEqual(self.login_api(player, 'Alice').status_code, 401)
        self.assertEqual(self.admin.get(REGISTRATION).json['requests'], [])

    def test_rate_limit_outlasts_rejection_and_smtp_is_optional_for_requests(self):
        from files.registration import REQUESTS_PER_WINDOW

        self.set_mode('approval')
        self.app.config['SMTP_HOST'] = ''
        self.assertFalse(self.admin.get(REGISTRATION).json['smtp_ready'])
        self.assertEqual(self.action('POST', '/smtp-test').status_code, 409)
        for i in range(REQUESTS_PER_WINDOW):
            player = self.app.test_client()
            self.assertEqual(self.submit(player, f'Player {i}', 'approval').status_code, 303)
            pending = self.admin.get(REGISTRATION).json['requests'][0]
            self.assertEqual(self.action('POST', f"/requests/{pending['id']}/reject").status_code, 200)
        self.assertEqual(self.submit(self.app.test_client(), 'Late player', 'approval').status_code, 429)

    def test_smtp_test_uses_tls_before_login_and_fixed_recipient(self):
        with patch('files.registration.smtplib.SMTP') as smtp:
            self.assertEqual(self.action('POST', '/smtp-test').status_code, 200)
            smtp.assert_called_once_with(SMTP_ENV['SMTP_HOST'], 587, timeout=5)
            transport = smtp.return_value.__enter__.return_value
            self.assertEqual([call[0] for call in transport.method_calls], ['starttls', 'login', 'send_message'])
            context = transport.starttls.call_args.kwargs['context']
            self.assertTrue(context.check_hostname)
            self.assertEqual(transport.send_message.call_args.args[0]['To'], SMTP_ENV['SMTP_ADMIN_TO'])
        self.app.config['SMTP_SECURITY'] = 'ssl'
        with patch('files.registration.smtplib.SMTP_SSL') as smtp:
            self.assertEqual(self.action('POST', '/smtp-test').status_code, 200)
            self.assertEqual(smtp.call_args.args, (SMTP_ENV['SMTP_HOST'], 465))
            self.assertTrue(smtp.call_args.kwargs['context'].check_hostname)

    def test_older_database_gains_tables_and_preserves_accounts(self):
        from files.app import create_app
        from files.models import RegistrationInvite, RegistrationPolicy, RegistrationRequest

        self.assertEqual(self.submit(self.app.test_client(), 'Existing').location, '/')
        with self.app.app_context(), self.db.engine.begin() as connection:
            for model in (RegistrationInvite, RegistrationPolicy, RegistrationRequest):
                model.__table__.drop(connection)
        with patch.dict(os.environ, self.env):
            upgraded = create_app()
        with upgraded.app_context():
            self.addCleanup(self.db.engine.dispose)
        existing = upgraded.test_client()
        self.assertEqual(self.login_api(existing, 'Existing').status_code, 200)
        self.assertEqual(self.submit(upgraded.test_client(), 'Another').location, '/')
