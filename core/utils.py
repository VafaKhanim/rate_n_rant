from django.conf import settings
from hashids import Hashids


hashids = Hashids(
    salt=settings.HASHID_SALT,
    min_length=getattr(settings, 'HASHID_MIN_LENGTH', 8)
)