"""Administration actions for server operators."""
from contextlib import closing
from datetime import datetime, timezone
import os
import shutil
import sqlite3
import tempfile
import time

from flask import Blueprint, send_file
from flask_login import current_user, login_required
from sqlalchemy import func

from ..database import api_error, log_exception
from ..extensions import db
from ..models import Game, GameCopy, User, Wish

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


@admin_bp.before_request
@login_required
def require_admin():
    if not current_user.is_admin:
        return api_error('Du hast keine Berechtigung für diese Aktion.', 403)


@admin_bp.get('/overview')
def overview():
    regular_games = (
        db.select(Game.id).join(User, User.id == Game.user_id).where(User.is_admin.is_(False)).cte()
    )
    copies = db.select(func.count()).select_from(GameCopy).join(regular_games, GameCopy.game_id == regular_games.c.id)
    wishes = db.select(func.count()).select_from(Wish).join(User, User.id == Wish.user_id)
    statement = db.select(
        db.select(func.count()).select_from(User).scalar_subquery().label('accounts'),
        db.select(func.count()).select_from(User).where(User.is_admin.is_(True)).scalar_subquery().label('admins'),
        db.select(func.count()).select_from(regular_games).scalar_subquery().label('games'),
        copies.where(GameCopy.format == 'Digital').scalar_subquery().label('digital'),
        copies.where(GameCopy.format == 'Physisch').scalar_subquery().label('physical'),
        wishes.where(User.is_admin.is_(False)).scalar_subquery().label('wishes'),
    )
    totals = dict(db.session.execute(statement).mappings().one())
    return {**totals, 'copies': totals['digital'] + totals['physical']}


@admin_bp.post('/backup')
def export_database():
    download = None
    try:
        # SQLite's backup API includes committed WAL data and produces a coherent
        # standalone database while other connections continue using the source.
        with tempfile.TemporaryDirectory(prefix='games-collection-backup-') as directory:
            path = os.path.join(directory, 'database.db')
            deadline = time.monotonic() + 20

            def progress(status, remaining, total):
                if time.monotonic() > deadline:
                    raise TimeoutError('SQLite backup deadline exceeded')

            source = db.engine.raw_connection()
            try:
                with closing(sqlite3.connect(path)) as destination:
                    source.driver_connection.backup(destination, pages=256, progress=progress, sleep=0.05)
            finally:
                source.close()
            # Anonymous temporary file stays open for streaming, and is removed
            # automatically when the WSGI server closes the response iterable.
            download = tempfile.TemporaryFile()
            with open(path, 'rb') as snapshot:
                shutil.copyfileobj(snapshot, download)
            size = download.tell()
            download.seek(0)
        stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d_%H-%M-%S_UTC')
        response = send_file(download, mimetype='application/vnd.sqlite3', as_attachment=True,
                             download_name=f'Games-Collection-Backup-{stamp}.db', conditional=False, etag=False)
        response.content_length = size
        response.headers['X-Content-Type-Options'] = 'nosniff'
        return response
    except (OSError, sqlite3.Error, TimeoutError):
        if download is not None:
            download.close()
        log_exception('Datenbank-Backup fehlgeschlagen')
        return api_error('Das Backup konnte nicht erstellt werden. Bitte versuche es später erneut.', 503)
