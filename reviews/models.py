from django.db import models
from titles.models import Movie
from accounts.models import CustomUser

class Review(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(1, 11)]

    likes = models.ManyToManyField('accounts.CustomUser', related_name='liked_reviews', blank=True)
    is_spoiler = models.BooleanField(default=False)

    # Yeni əlavə olunan sahə: Rəyi gizlətmək üçün (moderasiya məqsədilə)
    is_hidden = models.BooleanField(default=False, help_text="Moderatorlar tərəfindən gizlədilmiş rəy.")

    user = models.ForeignKey('accounts.CustomUser', on_delete=models.CASCADE, related_name='reviews')
    movie = models.ForeignKey('titles.Movie', on_delete=models.CASCADE, related_name='reviews')  # 'Movie' əvəzinə 'titles.Movie' istifadə olunmalıdır
    rating = models.IntegerField(choices=RATING_CHOICES)

    # review_text üçün max_length əlavə edildi
    review_text = models.TextField(blank=True, null=True, max_length=2000)  # Məsələn, 2000 simvol limiti

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'movie')  # 1 user 1 movie-ə 1 review
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} → {self.movie.title} ({self.rating})"

