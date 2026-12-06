"""Shared avatar catalog and validation for Web and Android."""
import base64
import binascii
from io import BytesIO

from flask import url_for
from PIL import Image, ImageOps

from .extensions import db
from .models import UserAvatar

PRESETS = {
    'neon-pilotin': 'Neon-Pilotin',
    'pixel-schleim': 'Pixel-Schleim',
    'runenmagierin': 'Runen\u00admagierin',
    'arcade-roboter': 'Arcade-Roboter',
    'dungeon-fuchs': 'Dungeon-Fuchs',
    'mondritter': 'Mondritter',
}
AVATAR_SIZE = 256
MAX_PHOTO_BYTES = 96 * 1024
MAX_AVATAR_REQUEST = 132 * 1024


def preset_url(preset):
    return url_for('static', filename=f'avatars/{preset}.webp')


def avatar_presets():
    return [{'id': preset, 'label': label, 'url': preset_url(preset)}
            for preset, label in PRESETS.items()]


def avatar_fields(record=None):
    preset = url = None
    if record and record.preset in PRESETS:
        preset = record.preset
        url = preset_url(preset)
    elif record and record.digest:
        url = url_for('avatars.avatar_image', user_id=record.user_id, digest=record.digest)
    return {'avatar_preset': preset, 'avatar_url': url}


def avatar_for(user_id):
    return avatar_fields(db.session.get(UserAvatar, user_id))


def decode_photo(value):
    message = 'Das Profilbild muss als gültiges JPEG mit höchstens 512 Pixeln Kantenlänge und 96 KiB vorliegen.'
    if not isinstance(value, str) or not 0 < len(value) <= MAX_PHOTO_BYTES * 4 // 3:
        raise ValueError(message)
    try:
        data = base64.b64decode(value, validate=True)
        with Image.open(BytesIO(data), formats=['JPEG']) as image:
            if not 0 < max(image.size) <= 512:
                raise ValueError(message)
            photo = ImageOps.fit(ImageOps.exif_transpose(image).convert('RGB'),
                                 (AVATAR_SIZE, AVATAR_SIZE), Image.Resampling.LANCZOS)
            output = BytesIO()
            photo.save(output, 'JPEG', quality=85)
            return output.getvalue()
    except (binascii.Error, OSError, Image.DecompressionBombError) as error:
        raise ValueError(message) from error
