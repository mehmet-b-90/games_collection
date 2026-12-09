"""Publication settings and validation for the instance's imprint."""
from email.errors import HeaderParseError
from email.headerregistry import Address

from .extensions import db
from .models import Imprint
from .validation import validate_text

IMPRINT_FIELDS = {
    'first_name': ('Vorname', 120),
    'last_name': ('Nachname', 120),
    'address': ('Adresse', 800),
    'email': ('E-Mail-Adresse', 254),
    'phone': ('Telefonnummer', 80),
}


def imprint_enabled():
    return db.session.scalar(db.select(Imprint.enabled).where(Imprint.id == 1)) is True


def imprint_settings():
    imprint = db.session.get(Imprint, 1)
    if imprint is None:
        return {'enabled': False, **dict.fromkeys(IMPRINT_FIELDS, '')}
    return {'enabled': imprint.enabled, **{key: getattr(imprint, key) for key in IMPRINT_FIELDS}}


def validate_imprint(payload):
    if (not isinstance(payload, dict) or set(payload) != {'enabled', *IMPRINT_FIELDS}
            or type(payload['enabled']) is not bool):
        raise ValueError('Der Veröffentlichungsschalter und alle Impressumsfelder werden erwartet.')

    enabled = payload['enabled']
    fields = {}
    for key, (label, maximum) in IMPRINT_FIELDS.items():
        value = payload[key]
        if not isinstance(value, str):
            raise ValueError(f'„{label}“ muss Text sein.')
        if key == 'address':
            value = value.replace('\r\n', '\n').replace('\r', '\n')
        if any((ord(char) < 32 or ord(char) == 127 or 0xD800 <= ord(char) <= 0xDFFF)
               and not (key == 'address' and char == '\n') for char in value):
            raise ValueError(f'„{label}“ enthält ungültige Zeichen.')
        required = enabled and key in {'first_name', 'last_name', 'address'}
        fields[key] = validate_text(value, label, maximum, required=required) or ''

    if fields['email']:
        try:
            address = Address(addr_spec=fields['email'])
            if not (address.username and address.domain) or any(char.isspace() for char in fields['email']):
                raise ValueError
        except (HeaderParseError, ValueError):
            raise ValueError('Gib eine gültige E-Mail-Adresse ein.') from None
    if fields['phone'] and not any(char.isdecimal() for char in fields['phone']):
        raise ValueError('Gib eine gültige Telefonnummer ein.')
    if enabled and not (fields['email'] or fields['phone']):
        raise ValueError('Gib eine E-Mail-Adresse oder eine Telefonnummer an.')
    return {'enabled': enabled, **fields}
