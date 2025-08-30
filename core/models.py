from django.db import models
from django.utils.text import slugify
from core.utils import hashids


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class HashidMixin(models.Model):
    @property
    def hashid(self):
        return hashids.encode(self.id)

    @classmethod
    def get_by_hashid(cls, hashid):
        try:
            decoded_id = hashids.decode(hashid)[0]
            return cls.objects.get(id=decoded_id)
        except (IndexError, cls.DoesNotExist):
            return None

    class Meta:
        abstract = True


class SlugMixin(models.Model):
    slug = models.SlugField(unique=True, blank=True)

    def generate_slug_source(self):
        return getattr(self, 'name', None) or getattr(self, 'title', None) or str(self.id)

    def save(self, *args, **kwargs):
        if not self.slug:
            source = self.generate_slug_source()
            self.slug = slugify(source)
        super().save(*args, **kwargs)

    class Meta:
        abstract = True


class BaseModel(TimestampedModel, HashidMixin):
    """
    Əgər model sadəcə hashid və timestamp istəsə, buradan miras alsın.
    """
    class Meta:
        abstract = True


class SluggedBaseModel(BaseModel, SlugMixin):
    """
    Əgər həm slug, həm də hashid istəyirsənsə, buradan miras alsın.
    """
    class Meta:
        abstract = True

