"""Reset an administrator's password from the server container."""
from contextlib import closing
from secrets import token_urlsafe
import sqlite3

import click
from werkzeug.security import generate_password_hash

from .config import database_path
from .validation import normalize_username


@click.command()
@click.argument('benutzername', required=False)
def main(benutzername):
    """Generiert ein neues Passwort für ein bestehendes Admin-Konto."""
    statement = 'SELECT id FROM user WHERE is_admin = 1'
    parameters = ()
    if benutzername is not None:
        statement += ' AND username_key = ?'
        parameters = (normalize_username(benutzername),)

    password = token_urlsafe(32)
    password_hash = generate_password_hash(password)
    uri = f'{database_path().as_uri()}?mode=rw'
    try:
        # Open the existing database directly, without running app startup migrations.
        with closing(sqlite3.connect(uri, uri=True, timeout=15)) as connection, connection:
            connection.execute('BEGIN IMMEDIATE')
            admins = connection.execute(statement + ' LIMIT 2', parameters).fetchall()
            if not admins:
                raise click.ClickException('Kein passendes Admin-Konto gefunden.')
            if len(admins) > 1:
                raise click.ClickException('Mehrere Admin-Konten vorhanden. Gib den Benutzernamen als Argument an.')
            updated = connection.execute('UPDATE user SET password = ? WHERE id = ?', (password_hash, admins[0][0]))
            if updated.rowcount != 1:
                raise click.ClickException('Das Passwort konnte nicht gespeichert werden.')
    except sqlite3.Error:
        raise click.ClickException('Das Passwort konnte nicht gespeichert werden. Prüfe Datenbankpfad und Schreibrechte.') from None

    click.echo(password)


if __name__ == '__main__':
    main()
