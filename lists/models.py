from django.db import models
from accounts.models import CustomUser
from titles.models import Movie
from django.db.models import UniqueConstraint, F

class List(models.Model):
    """
    İstifadəçinin yarada biləcəyi fərdi film siyahısı modelini təyin edir.
    """
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='lists')
    movies = models.ManyToManyField(Movie, related_name='in_lists', blank=True)
    is_private = models.BooleanField(default=False)
    is_curator_list = models.BooleanField(default=False)  # Yeni: Kürator siyahısı olub-olmadığını göstərir
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    like_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.user.username}'s List: {self.name}"

    class Meta:
        ordering = ['-created_at']
        unique_together = ('user', 'name')

class ListLike(models.Model):
    """
    İstifadəçilərin listləri bəyənməsini izləyən köməkçi model.
    """
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='list_likes')
    list = models.ForeignKey(List, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            UniqueConstraint(fields=['user', 'list'], name='unique_list_like')
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} liked {self.list.name}"
