from django.contrib.auth.models import AbstractUser
from django.db import models
from core.models import BaseModel, TimestampedModel
from django.utils import timezone
from core.validators import validate_username
from django.core.exceptions import ValidationError
from accounts.utils import assign_badges_to_user
from django.utils.timezone import now



ROLE_CHOICES = (
    ('user', 'User'),
    ('curator', 'Curator'),
    ('moderator', 'Moderator'),
    ('admin', 'Admin'),
)

class CustomUser(AbstractUser, BaseModel):
    email = models.EmailField(unique=True)
    username = models.CharField(
        unique=True,
        validators=[validate_username],
        help_text="Yalnız hərf, rəqəm və alt xətt (_) istifadə oluna bilər. 3-20 simvol."
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    is_verified = models.BooleanField(default=False, help_text="Mavi tik - rəsmi hesab")
    is_activated = models.BooleanField(default=False, help_text="Email təsdiqi və hesab aktivliyi")
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True, null=True, max_length=500)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return f"{self.username}, {self.role}"

    def get_avatar_url(self) -> str:
        if self.avatar:
            return self.avatar.url
        return '/static/images/default-avatar.png'





class Follow(TimestampedModel):
    follower = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='following'
    )
    followed = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='followers'
    )

    class Meta:
        unique_together = ('follower', 'followed')
        indexes = [
            models.Index(fields=['follower', 'created_at']),
            models.Index(fields=['followed', 'created_at']),
        ]
        ordering = ['-created_at']

    def clean(self):
        if self.follower == self.followed:
            raise ValidationError("İstifadəçi özünü izləyə bilməz.")
        if self.follower.role != 'user' or self.followed.role != 'user':
            raise ValidationError("Yalnız adi istifadəçilər bir-birini izləyə bilər.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.follower.username} → {self.followed.username}"




class Badge(TimestampedModel):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    icon = models.ImageField(upload_to='badges/', null=True, blank=True)
    criteria = models.JSONField(default=dict)  # Məsələn: {"review_count": 20, "followers_count": 50}
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def can_be_awarded_to(self, user):
        stats = getattr(user, 'stats', None)
        if not stats or user.role != 'user':
            return False

        for key, required_value in self.criteria.items():
            actual_value = getattr(stats, key, 0)
            if actual_value < required_value:
                return False
        return True


class UserBadge(TimestampedModel):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'badge')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.badge.name}"




class UserStats(models.Model):
    user = models.OneToOneField('CustomUser', on_delete=models.CASCADE, related_name='stats')
    review_count = models.PositiveIntegerField(default=0)
    discussion_count = models.PositiveIntegerField(default=0)
    list_like_count = models.PositiveIntegerField(default=0)
    profile_views = models.PositiveIntegerField(default=0)
    followers_count = models.PositiveIntegerField(default=0)
    following_count = models.PositiveIntegerField(default=0)
    lists_created = models.PositiveIntegerField(default=0)
    reviews_liked_count = models.PositiveIntegerField(default=0) #total_likes_on_own_reviews kimi hesablanir
    discussions_participated = models.PositiveIntegerField(default=0)
    watchlist_count = models.PositiveIntegerField(default=0) #bunu whatchlistde ne qeder film var kimi hesablayacaq yoxsa whatchlist hamida bir dene olur
    badges_earned_count = models.PositiveIntegerField(default=0)
    last_active = models.DateTimeField(auto_now=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} Stats"

    def total_activity(self):
        return (
            self.review_count +
            self.discussion_count +
            self.list_like_count +
            self.reviews_liked_count +
            self.discussions_participated +
            self.lists_created +
            self.watchlist_count
        )

    def days_active(self):
        delta = now() - self.joined_at
        return max(delta.days, 1)

    def clean(self):
        if self.user.role != 'user':
            raise ValidationError("Yalnız adi istifadəçilərin statistikası qeyd olunmalıdır.")

    def save(self, *args, **kwargs):
        self.clean()
        watchlist = self.user.watchlist.first()
        if watchlist:
            self.watchlist_count = watchlist.movies.count()
        else:
            self.watchlist_count = 0
        super().save(*args, **kwargs)

        # assign_badges_to_user(self.user)





