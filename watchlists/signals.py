from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Watchlist
from accounts.models import CustomUser  # istifadə etdiyin user modeli

@receiver(post_save, sender=CustomUser)
def create_user_watchlist(sender, instance, created, **kwargs):
    if created and instance.role == 'user':
        Watchlist.objects.create(user=instance)