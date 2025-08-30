from django.db import models
from accounts.models import CustomUser  # CustomUser modelini import edin
from titles.models import Movie  # Filmlər üçün Movie modelini import edin

class Watchlist(models.Model):
    """
    Hər bir istifadəçi üçün fərdi izləmə siyahısı modelini təyin edir.
    Bir istifadəçinin yalnız bir izləmə siyahısı ola bilər.
    """
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='watchlist', unique=True)
    movies = models.ManyToManyField(Movie, related_name='watchlisted_by', blank=True)

    def __str__(self):
        return f"{self.user.username}'s Watchlist"

    class Meta:
        verbose_name = "Watchlist"
        verbose_name_plural = "Watchlists"
