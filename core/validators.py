import re
from django.core.exceptions import ValidationError


def validate_username(value):
    """Username validator"""
    if not re.match(r'^[a-zA-Z0-9_]+$', value):
        raise ValidationError("İstifadəçi adı yalnız hərf, rəqəm və _ ola bilər")

    if len(value) < 3:
        raise ValidationError("İstifadəçi adı ən azı 3 simvol olmalıdır")

    if len(value) > 20:
        raise ValidationError("İstifadəçi adı maksimum 20 simvol ola bilər")


def validate_bio_length(value):
    """Bio uzunluq validator"""
    if len(value) > 500:
        raise ValidationError("Bio maksimum 500 simvol ola bilər")