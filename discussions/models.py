from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Discussion(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='discussions')
    movie = models.ForeignKey('titles.Movie', on_delete=models.CASCADE, related_name='discussions')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')

    title = models.CharField(max_length=255, blank=True, null=True, help_text="Yalnız əsas müzakirələr üçün başlıq.")

    content = models.TextField()
    is_spoiler = models.BooleanField(default=False)
    locked = models.BooleanField(default=False)
    violent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.movie.title} - {self.title or self.content[:30]}"


class Vote(models.Model):
    VOTE_CHOICES = (
        (1, 'Upvote'),
        (-1, 'Downvote'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='votes')
    discussion = models.ForeignKey(Discussion, on_delete=models.CASCADE, related_name='votes')
    vote_type = models.SmallIntegerField(choices=VOTE_CHOICES, validators=[MinValueValidator(-1), MaxValueValidator(1)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'discussion')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} {self.get_vote_type_display()} on {self.discussion.id}"



class Report(models.Model):
    REPORT_STATUS_CHOICES = (
        ('pending', 'Gözləyir'),
        ('resolved', 'Həll Olundu'),
        ('rejected', 'Rədd Edildi'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reports_made')
    discussion = models.ForeignKey(Discussion, on_delete=models.CASCADE, related_name='reports')
    reason = models.TextField(help_text="Hesabatın səbəbi.")
    status = models.CharField(max_length=20, choices=REPORT_STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='reports_resolved')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Report by {self.user.username} on Discussion {self.discussion.id} - Status: {self.status}"
