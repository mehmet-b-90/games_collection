"""Publication state for the instance's operator-provided privacy policy."""
from .extensions import db
from .models import PrivacyPolicy

MAX_PRIVACY_MARKDOWN = 50_000


def get_privacy_policy():
    return db.session.get(PrivacyPolicy, 1)


def privacy_enabled():
    policy = get_privacy_policy()
    return policy is not None and policy.enabled
