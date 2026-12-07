"""Server policy and mail delivery for registration."""
from dataclasses import dataclass, field
from email.errors import HeaderParseError
from email.headerregistry import Address
from email.message import EmailMessage
from hashlib import sha256
import re
import smtplib
import ssl
from time import time

from flask import current_app

from .extensions import db
from .models import RegistrationInvite, RegistrationPolicy, RegistrationRequest

REGISTRATION_MODES = {
    'open': ('open',),
    'invite': ('invite',),
    'approval': ('approval',),
    'both': ('invite', 'approval'),
}
DEFAULT_INVITE_DAYS = 7
MAX_INVITE_DAYS = 30
REQUEST_WINDOW = 600
REQUESTS_PER_WINDOW = 5
MAX_PENDING_REQUESTS = 50
MAIL_RETRY_INTERVAL = 60
INVITE_TOKEN_PATTERN = re.compile(r'[A-Za-z0-9_-]{43}')


def get_policy():
    return db.session.get(RegistrationPolicy, 1, populate_existing=True)


def token_digest(token):
    return sha256(token.encode('ascii')).hexdigest()


def find_valid_invite(token, now):
    if not INVITE_TOKEN_PATTERN.fullmatch(token):
        return None
    return db.session.scalar(db.select(RegistrationInvite).where(
        RegistrationInvite.token_digest == token_digest(token), RegistrationInvite.expires_at > now,
    ))


@dataclass(frozen=True)
class MailSettings:
    host: str
    port: int
    security: str
    username: str
    password: str = field(repr=False)
    sender: str
    recipient: str


def mail_settings():
    config = current_app.config
    host, security = config['SMTP_HOST'], config['SMTP_SECURITY']
    username, password = config['SMTP_USERNAME'], config['SMTP_PASSWORD']
    if not host or security not in {'ssl', 'starttls'} or bool(username) != bool(password):
        return None
    try:
        port = int(config['SMTP_PORT'] or ('465' if security == 'ssl' else '587'))
        sender = Address(addr_spec=config['SMTP_FROM'])
        recipient = Address(addr_spec=config['SMTP_ADMIN_TO'])
    except (HeaderParseError, ValueError):
        return None
    if not 1 <= port <= 65535 or not all(a.username and a.domain for a in (sender, recipient)):
        return None
    return MailSettings(host, port, security, username, password, sender.addr_spec, recipient.addr_spec)


def send_registration_mail(settings, *, test=False):
    message = EmailMessage()
    message['From'] = settings.sender
    message['To'] = settings.recipient
    message['Subject'] = 'Games Collection – ' + ('SMTP-Test' if test else 'Neue Registrierungsanfrage')
    message.set_content(
        'Games Collection hat diese Testnachricht über den konfigurierten SMTP-Server gesendet.' if test else
        'Eine neue Registrierungsanfrage wartet auf deine Entscheidung. '
        'Öffne in Games Collection die Serververwaltung und wähle „Registrierung“.'
    )
    tls = ssl.create_default_context()
    try:
        if settings.security == 'ssl':
            server = smtplib.SMTP_SSL(settings.host, settings.port, timeout=5, context=tls)
        else:
            server = smtplib.SMTP(settings.host, settings.port, timeout=5)
        with server as connection:
            if settings.security == 'starttls':
                connection.starttls(context=tls)
            if settings.username:
                connection.login(settings.username, settings.password)
            connection.send_message(message)
    except (OSError, ValueError) as error:
        # SMTP replies may include addresses or other provider details.
        current_app.logger.warning('SMTP-Versand fehlgeschlagen (%s).', type(error).__name__)
        return False
    return True


def notify_registration_request(request_id, settings):
    if settings is None:
        return 'unavailable'
    now = int(time())
    claimed = db.session.execute(db.update(RegistrationRequest).where(
        RegistrationRequest.id == request_id, RegistrationRequest.mail_status != 'sent',
        RegistrationRequest.mail_attempt_at <= now - MAIL_RETRY_INTERVAL,
    ).values(mail_attempt_at=now, mail_status='pending')).rowcount
    db.session.commit()
    if not claimed:
        return 'skipped'
    status = 'sent' if send_registration_mail(settings) else 'failed'
    db.session.execute(db.update(RegistrationRequest).where(
        RegistrationRequest.id == request_id, RegistrationRequest.mail_attempt_at == now,
    ).values(mail_status=status))
    db.session.commit()
    return status
