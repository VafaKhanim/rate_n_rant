from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Review
from titles.models import Movie
from django.db.models import Avg, Count
from accounts.utils import assign_badges_to_user

def update_movie_rating_stats(movie):
    stats = movie.reviews.aggregate(
        avg_rating=Avg('rating'),
        rating_count=Count('rating'),
        review_count=Count('id'),
    )
    movie.average_rating = stats['avg_rating'] or 0.0
    movie.rating_count = stats['rating_count'] or 0
    movie.review_count = stats['review_count'] or 0
    movie.save(update_fields=["average_rating", "rating_count", "review_count"])


@receiver(post_save, sender=Review)
def update_rating_on_save(sender, instance, **kwargs):
    update_movie_rating_stats(instance.movie)
    assign_badges_to_user(instance.user)


@receiver(post_delete, sender=Review)
def update_rating_on_delete(sender, instance, **kwargs):
    update_movie_rating_stats(instance.movie)
    assign_badges_to_user(instance.user)
