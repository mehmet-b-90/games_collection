import os
from ipaddress import ip_network
from pathlib import Path

APP_VERSION = Path(__file__).with_name('VERSION').read_text(encoding='utf-8').strip()
MAX_PLAYTIME_MINUTES = 59_999_999

PLATFORMS = {
    'Amazon Games', 'Battle.net', 'EA app', 'Epic Games Store', 'GOG.com',
    'Nintendo 3DS', 'Nintendo DS', 'Nintendo Entertainment System (NES)',
    'Super Nintendo Entertainment System (SNES)', 'Nintendo 64 (N64)',
    'GameCube', 'Game Boy', 'Game Boy Color', 'Game Boy Advance',
    'Sega Game Gear', 'Sega Mega Drive', 'Sega Dreamcast', 'Sega Mega CD',
    'Sega Master System', 'Wii', 'Wii U', 'PlayStation 4', 'PlayStation 5',
    'Rockstar Games Launcher', 'Steam', 'Switch', 'Switch 2',
    'Ubisoft Connect', 'XBOX One', 'XBOX PC', 'XBOX Series'
}

def database_path():
    return Path(os.path.abspath(os.environ.get('DATABASE_PATH', '/app/data/database.db')))


def configure_app(app):
    secret_key = os.environ.get('SECRET_KEY')
    if not secret_key:
        raise RuntimeError('SECRET_KEY muss als Umgebungsvariable gesetzt sein.')
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    secure_cookie = os.environ.get('SESSION_COOKIE_SECURE', '').lower() in {'1', 'true', 'yes'}
    app.config.update(
        APP_VERSION=APP_VERSION,
        SECRET_KEY=secret_key,
        SQLALCHEMY_DATABASE_URI=f'sqlite:///{path}',
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_ENGINE_OPTIONS={'connect_args': {'timeout': 15}, 'hide_parameters': True},
        MAX_CONTENT_LENGTH=64 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=secure_cookie,
        REMEMBER_COOKIE_SECURE=secure_cookie,
        REMEMBER_COOKIE_SAMESITE='Lax',
        LOGIN_TRUSTED_PROXIES=tuple(
            ip_network(network.strip())
            for network in os.environ.get('LOGIN_TRUSTED_PROXIES', '').split(',') if network.strip()
        ),
        TWITCH_CLIENT_ID=os.environ.get('TWITCH_CLIENT_ID', ''),
        TWITCH_CLIENT_SECRET=os.environ.get('TWITCH_CLIENT_SECRET', ''),
        STEAM_WEB_API_KEY=os.environ.get('STEAM_WEB_API_KEY', '').strip(),
        STEAM_PUBLIC_URL=os.environ.get('STEAM_PUBLIC_URL', '').strip(),
        PLAYSTATION_CLIENT_ID=os.environ.get('PLAYSTATION_CLIENT_ID', '').strip(),
        PLAYSTATION_CLIENT_SECRET=os.environ.get('PLAYSTATION_CLIENT_SECRET', ''),
        PLAYSTATION_LOCAL_HTTP_PORT=os.environ.get('PLAYSTATION_LOCAL_HTTP_PORT', '').strip(),
        SMTP_HOST=os.environ.get('SMTP_HOST', '').strip(),
        SMTP_PORT=os.environ.get('SMTP_PORT', '').strip(),
        SMTP_SECURITY=os.environ.get('SMTP_SECURITY', 'starttls').strip().lower(),
        SMTP_USERNAME=os.environ.get('SMTP_USERNAME', '').strip(),
        SMTP_PASSWORD=os.environ.get('SMTP_PASSWORD', ''),
        SMTP_FROM=os.environ.get('SMTP_FROM', '').strip(),
        SMTP_ADMIN_TO=os.environ.get('SMTP_ADMIN_TO', '').strip(),
    )
