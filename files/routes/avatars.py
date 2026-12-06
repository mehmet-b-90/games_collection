"""Account avatar writes and authenticated reads of uploaded images."""
from hashlib import sha256

from flask import Blueprint, Response, request
from flask_login import current_user, login_required
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import undefer

from .friends import pair_with
from ..avatars import PRESETS, avatar_fields, decode_photo
from ..database import api_error, commit_changes
from ..extensions import db
from ..models import UserAvatar

avatars_bp = Blueprint('avatars', __name__, url_prefix='/api')


@avatars_bp.put('/account/avatar')
@login_required
def update_avatar():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or set(payload) not in ({'preset'}, {'photo'}):
        return api_error('Wähle einen Gaming-Avatar, ein eigenes Bild oder das Standardprofilbild.')
    preset = payload.get('preset')
    if preset is not None and (not isinstance(preset, str) or preset not in PRESETS):
        return api_error('Dieser Gaming-Avatar ist nicht verfügbar.')
    photo = None
    if 'photo' in payload:
        try:
            photo = decode_photo(payload['photo'])
        except ValueError as error:
            return api_error(str(error))

    user_id = current_user.id
    record = None
    if preset is None and photo is None:
        UserAvatar.query.filter_by(user_id=user_id).delete()
    else:
        digest = sha256(photo).hexdigest() if photo is not None else None
        values = {'preset': preset, 'digest': digest, 'data': photo}
        statement = insert(UserAvatar).values(user_id=user_id, **values)
        db.session.execute(statement.on_conflict_do_update(index_elements=['user_id'], set_=values))
        record = UserAvatar(user_id=user_id, **values)
    return commit_changes() or avatar_fields(record)


@avatars_bp.get('/avatars/<int:user_id>/<digest>')
@login_required
def avatar_image(user_id, digest):
    missing = 'Das Profilbild ist nicht verfügbar.'
    if not 0 < user_id <= 2**63 - 1 or len(digest) != 64:
        return api_error(missing, 404)
    if current_user.id != user_id:
        pair = pair_with(user_id)
        if current_user.is_admin or pair is None or pair.status != 'accepted':
            return api_error(missing, 404)
    record = UserAvatar.query.options(undefer(UserAvatar.data)).filter_by(user_id=user_id, digest=digest).first()
    if record is None:
        return api_error(missing, 404)
    return Response(record.data, mimetype='image/jpeg', headers={'X-Content-Type-Options': 'nosniff'})
