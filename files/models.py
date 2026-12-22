from flask_login import UserMixin
from .config import MAX_PLAYTIME_MINUTES
from .extensions import db

PLAYTIME_CONSTRAINT = (
    "playtime_minutes IS NULL OR "
    f"(typeof(playtime_minutes) = 'integer' AND playtime_minutes BETWEEN 0 AND {MAX_PLAYTIME_MINUTES})"
)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    username_key = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)
    ui_theme = db.Column(db.String(20), nullable=False, default='cinematic', server_default='cinematic')
    games = db.relationship('Game', backref='owner', cascade='all, delete-orphan', passive_deletes=True)
    security = db.relationship('AccountSecurity', uselist=False, cascade='all, delete-orphan', passive_deletes=True)

    def get_id(self):
        version = self.security.session_version if self.security else None
        return f'{self.id}:{version}' if version else str(self.id)

    def to_dict(self):
        return {'id': self.id, 'username': self.username, 'is_admin': self.is_admin}


class AccountSecurity(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    session_version = db.Column(db.String(32))
    secret = db.Column(db.LargeBinary)
    last_step = db.Column(db.Integer)
    recovery_hashes = db.Column(db.JSON, nullable=False, default=list)
    pending = db.Column(db.JSON)


class TotpChallenge(db.Model):
    id = db.Column(db.String(43), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False, index=True)
    session_version = db.Column(db.String(32), nullable=False)
    password_tag = db.Column(db.String(64), nullable=False)
    expires_at = db.Column(db.Integer, nullable=False, index=True)


class LoginThrottle(db.Model):
    key = db.Column(db.String(64), primary_key=True)
    failures = db.Column(db.Integer, nullable=False)
    blocked_until = db.Column(db.Float, nullable=False)
    expires_at = db.Column(db.Float, nullable=False, index=True)


class Imprint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    enabled = db.Column(db.Boolean, nullable=False)
    first_name = db.Column(db.String(120), nullable=False)
    last_name = db.Column(db.String(120), nullable=False)
    address = db.Column(db.String(800), nullable=False)
    email = db.Column(db.String(254), nullable=False)
    phone = db.Column(db.String(80), nullable=False)
    __table_args__ = (
        db.CheckConstraint('id = 1'),
        db.CheckConstraint("NOT enabled OR (first_name <> '' AND last_name <> '' AND address <> '' "
                           "AND (email <> '' OR phone <> ''))"),
    )


class PrivacyPolicy(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    enabled = db.Column(db.Boolean, nullable=False)
    markdown = db.Column(db.Text, nullable=False)
    __table_args__ = (db.CheckConstraint('id = 1'),)


class RegistrationPolicy(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mode = db.Column(db.String(12), nullable=False)
    request_window = db.Column(db.Integer, nullable=False, default=0)
    request_count = db.Column(db.Integer, nullable=False, default=0)
    __table_args__ = (
        db.CheckConstraint('id = 1'),
        db.CheckConstraint("mode IN ('open', 'invite', 'approval', 'both')"),
    )


class RegistrationInvite(db.Model):
    id = db.Column(db.String(32), primary_key=True)
    token_digest = db.Column(db.String(64), unique=True, nullable=False)
    label = db.Column(db.String(80), nullable=False)
    expires_at = db.Column(db.Integer, index=True, nullable=False)


class RegistrationRequest(db.Model):
    id = db.Column(db.String(32), primary_key=True)
    username = db.Column(db.String(150), nullable=False)
    username_key = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.Integer, nullable=False)
    mail_attempt_at = db.Column(db.Integer, nullable=False, default=0)
    mail_status = db.Column(db.String(11), nullable=False, default='pending')


class UserGameDefaults(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    values = db.Column(db.JSON, nullable=False)


class UserAvatar(db.Model):
    __table_args__ = (
        db.CheckConstraint(
            '(preset IS NOT NULL AND digest IS NULL AND data IS NULL) OR '
            '(preset IS NULL AND digest IS NOT NULL AND data IS NOT NULL)',
            name='user_avatar_source',
        ),
    )
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    preset = db.Column(db.String(32))
    digest = db.Column(db.String(64))
    data = db.deferred(db.Column(db.LargeBinary))


class IgdbPlaytime(db.Model):
    igdb_id = db.Column(db.Integer, primary_key=True)
    durations = db.Column(db.JSON, nullable=False)


class GameGenreRefresh(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    completed_060 = db.Column(db.Boolean, nullable=False, default=False)
    themes_completed_060 = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    lease = db.Column(db.String(32))
    lease_until = db.Column(db.Float, nullable=False, default=0)


class IgdbAddonCatalog(db.Model):
    igdb_id = db.Column(db.Integer, primary_key=True)
    checked_at = db.Column(db.Integer, nullable=False)
    active_ids = db.Column(db.JSON, nullable=False)
    entries = db.Column(db.JSON, nullable=False)

    def options(self, owned_ids=()):
        ids = dict.fromkeys((*self.active_ids, *owned_ids))
        return [self.entries[str(addon_id)] for addon_id in ids if str(addon_id) in self.entries]


class Game(db.Model):
    __table_args__ = (
        db.CheckConstraint('rating IS NULL OR (rating >= 0 AND rating <= 10)', name='rating_range'),
        db.CheckConstraint("format IN ('Physisch', 'Digital')", name='valid_format'),
        db.CheckConstraint("status IN ('Nicht gespielt', 'Gespielt', 'Abgebrochen')", name='valid_status'),
        db.CheckConstraint(
            "release_date IS NULL OR (length(release_date) = 4 "
            "AND release_date GLOB '[0-9][0-9][0-9][0-9]' "
            "AND CAST(release_date AS INTEGER) BETWEEN 1900 AND 2100)",
            name='valid_release_year',
        ),
        db.CheckConstraint(
            "age_rating IS NULL OR age_rating IN "
            "('USK 0', 'USK 6', 'USK 12', 'USK 16', 'USK 18', "
            "'PEGI 3', 'PEGI 7', 'PEGI 12', 'PEGI 16', 'PEGI 18')",
            name='valid_age_rating',
        ),
        db.UniqueConstraint('user_id', 'igdb_id', name='unique_user_igdb_game'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    igdb_id = db.Column(db.Integer)
    igdb_url = db.Column(db.String(500))
    title = db.Column(db.String(200), nullable=False)
    cover_url = db.Column(db.String(500))
    release_date = db.Column(db.String(50))
    developer = db.Column(db.Text)
    publisher = db.Column(db.Text)
    game_engine = db.Column(db.Text)
    available_platforms = db.Column(db.Text)
    genres = db.Column(db.JSON(none_as_null=True))
    themes = db.Column(db.JSON(none_as_null=True))
    genre_lookup_pending = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    format = db.Column(db.String(50), nullable=False, default='Digital')
    rating = db.Column(db.Integer)
    playtime_minutes = db.Column(db.Integer, db.CheckConstraint(PLAYTIME_CONSTRAINT, name='playtime_range'))
    status = db.Column(db.String(50), nullable=False, default='Nicht gespielt')
    age_rating = db.Column(db.String(50))
    version = db.Column(db.Integer, nullable=False, default=1)
    __mapper_args__ = {'version_id_col': version}
    owned_platforms = db.relationship('GamePlatformOwnership', backref='game', lazy='selectin', cascade='all, delete-orphan', passive_deletes=True)
    copies = db.relationship('GameCopy', lazy='selectin', order_by='GameCopy.id',
                             cascade='all, delete-orphan', passive_deletes=True)
    unassigned_addons = db.relationship('GameAddon', lazy='selectin', order_by='GameAddon.addon_id',
                                       cascade='all, delete-orphan', passive_deletes=True)

    custom_cover = db.relationship('GameCover', lazy='selectin', uselist=False,
                                   cascade='all, delete-orphan', passive_deletes=True)
    igdb_playtime = db.relationship(
        IgdbPlaytime, primaryjoin='foreign(Game.igdb_id) == IgdbPlaytime.igdb_id',
        viewonly=True, lazy='joined',
    )
    playstation = db.relationship('PlayStationGame', lazy='selectin', uselist=False,
                                  cascade='all, delete-orphan', passive_deletes=True)
    addon_catalog = db.relationship(
        IgdbAddonCatalog, primaryjoin='foreign(Game.igdb_id) == IgdbAddonCatalog.igdb_id',
        viewonly=True, lazy='selectin',
    )

    def to_dict(self, *, include_playtime=True, include_addons=True):
        data = {column.name: getattr(self, column.name) for column in self.__table__.columns}
        data.pop('genre_lookup_pending')
        if not include_playtime:
            data.pop('playtime_minutes')
        elif self.playstation:
            platforms = {copy.platform for copy in self.copies}
            entries = [item for item in self.playstation.platforms if item['platform'] in platforms]
            if entries:
                data['playstation'] = entries
        data['owned_platform'] = ', '.join(item.platform for item in self.owned_platforms)
        data['copies'] = [item.to_dict(include_addons=include_addons) for item in self.copies]
        if self.igdb_playtime is not None:
            data['igdb_playtime'] = self.igdb_playtime.durations
        if include_addons:
            data['unassigned_addon_ids'] = [item.addon_id for item in self.unassigned_addons]
            owned_ids = set(data['unassigned_addon_ids'])
            for copy in data['copies']:
                owned_ids.update(copy['owned_addon_ids'])
            data['owned_addon_ids'] = sorted(owned_ids)
            if self.addon_catalog is not None:
                data['igdb_addons'] = self.addon_catalog.options(data['owned_addon_ids'])
        if self.custom_cover:
            data['custom_cover_url'] = f'/api/games/{self.id}/cover/{self.custom_cover.digest}'
        return data


class GameAddon(db.Model):
    """Previous DLC selections still waiting for the owner's first exemplar."""

    game_id = db.Column(db.Integer, db.ForeignKey('game.id', ondelete='CASCADE'), primary_key=True)
    addon_id = db.Column(db.Integer, primary_key=True)


class GameCopy(db.Model):
    __table_args__ = (
        db.CheckConstraint("format IN ('Physisch', 'Digital')", name='valid_copy_format'),
        db.CheckConstraint('length(edition) <= 80', name='copy_edition_length'),
    )
    id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.Integer, db.ForeignKey('game.id', ondelete='CASCADE'), nullable=False, index=True)
    platform = db.Column(db.String(50), nullable=False)
    format = db.Column(db.String(50), nullable=False)
    edition = db.Column(db.String(80), nullable=False, default='', server_default='')
    owned_addons = db.relationship('GameCopyAddon', lazy='selectin', order_by='GameCopyAddon.addon_id',
                                  cascade='all, delete-orphan', passive_deletes=True)

    @property
    def addon_ids(self):
        return [item.addon_id for item in self.owned_addons]

    def to_dict(self, *, include_addons=True):
        data = {'platform': self.platform, 'format': self.format, 'edition': self.edition}
        if include_addons:
            data['owned_addon_ids'] = self.addon_ids
        return data


class GameCopyAddon(db.Model):
    copy_id = db.Column(db.Integer, db.ForeignKey('game_copy.id', ondelete='CASCADE'), primary_key=True)
    addon_id = db.Column(db.Integer, primary_key=True)


class SchemaMigration(db.Model):
    name = db.Column(db.String(100), primary_key=True)


class GameCover(db.Model):
    game_id = db.Column(db.Integer, db.ForeignKey('game.id', ondelete='CASCADE'), primary_key=True)
    digest = db.Column(db.String(64), nullable=False)
    data = db.deferred(db.Column(db.LargeBinary, nullable=False))


class GamePlatformOwnership(db.Model):
    __table_args__ = (db.UniqueConstraint('game_id', 'platform', name='unique_game_platform'),)
    id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.Integer, db.ForeignKey('game.id', ondelete='CASCADE'), nullable=False)
    platform = db.Column(db.String(50), nullable=False)


class GameWriteReceipt(db.Model):
    __table_args__ = (
        db.UniqueConstraint('user_id', 'key', name='unique_user_game_write'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    key = db.Column(db.String(36), nullable=False)
    fingerprint = db.Column(db.String(64), nullable=False)
    response_body = db.Column(db.Text, nullable=False)
    response_status = db.Column(db.Integer, nullable=False)


class Friendship(db.Model):
    """One canonical pair, with explicit consent from the recipient."""
    __table_args__ = (
        db.UniqueConstraint('user_low', 'user_high', name='unique_friendship_pair'),
        db.CheckConstraint('user_low < user_high', name='ordered_friendship_pair'),
        db.CheckConstraint('requested_by = user_low OR requested_by = user_high', name='friendship_requester'),
        db.CheckConstraint("status IN ('pending', 'accepted')", name='friendship_status'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_low = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False, index=True)
    user_high = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False, index=True)
    requested_by = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    status = db.Column(db.String(16), nullable=False, default='pending')


class Wish(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    game_id = db.Column(db.Integer, primary_key=True)
    platform = db.Column(db.Integer, nullable=False)
    region = db.Column(db.String(80), nullable=False)
    snapshot = db.Column(db.JSON, nullable=False)
    created = db.Column(db.Date, nullable=False)
    web_seen = db.Column(db.Boolean, nullable=False)
    android_seen = db.Column(db.Boolean, nullable=False)


class SteamAccount(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    steam_id = db.Column(db.String(20), unique=True, nullable=False)
    display_name = db.Column(db.String(150), nullable=False)


class SteamLinkAttempt(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    token = db.Column(db.String(43), unique=True, nullable=False)
    expires = db.Column(db.Integer, nullable=False)


class SteamImportPreview(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('steam_account.user_id', ondelete='CASCADE'), primary_key=True)
    token = db.Column(db.String(43), unique=True, nullable=False)
    expires = db.Column(db.Integer, nullable=False)
    entries = db.Column(db.JSON, nullable=False)
    applied_ids = db.Column(db.JSON)


class SteamGame(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    app_id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.Integer, db.ForeignKey('game.id', ondelete='CASCADE'), index=True, nullable=False)
    game = db.relationship(Game)


class PlayStationImportPreview(db.Model):
    token = db.Column(db.String(43), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), index=True, nullable=False)
    account = db.Column(db.String(20), nullable=False)
    expires = db.Column(db.Integer, index=True, nullable=False)
    token_expires = db.Column(db.Integer, nullable=False)
    access = db.deferred(db.Column(db.LargeBinary, nullable=False))
    entries = db.Column(db.JSON, nullable=False)
    applied = db.Column(db.JSON)


class PlayStationGame(db.Model):
    game_id = db.Column(db.Integer, db.ForeignKey('game.id', ondelete='CASCADE'), primary_key=True)
    account = db.Column(db.String(20), nullable=False)
    sources = db.Column(db.JSON, nullable=False)
    platforms = db.Column(db.JSON, nullable=False)
    trophy_details = db.deferred(db.Column(db.JSON, nullable=False, default=dict))


class PlayStationTrophyAccess(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    account = db.Column(db.String(20), nullable=False)
    expires = db.Column(db.Integer, nullable=False, index=True)
    access = db.deferred(db.Column(db.LargeBinary, nullable=False))
