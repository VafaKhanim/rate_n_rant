from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db.models import F
from .models import List, ListLike
from accounts.models import UserStats

# --- ListLike modelindəki dəyişikliklərə əsasən UserStats-ı yeniləyən siqnallar ---

@receiver(post_save, sender=ListLike)
def increment_list_like_count(sender, instance, created, **kwargs):
    """
    ListLike obyekti yaradıldıqda userstats-da list_like_count-u artırır.
    """
    if created:
        try:
            stats = UserStats.objects.get(user=instance.user)
            stats.list_like_count = F('list_like_count') + 1
            stats.save(update_fields=['list_like_count'])
        except UserStats.DoesNotExist:
            UserStats.objects.create(user=instance.user, list_like_count=1)


@receiver(post_delete, sender=ListLike)
def decrement_list_like_count(sender, instance, **kwargs):
    """
    ListLike obyekti silindikdə userstats-da list_like_count-u azaldır.
    """
    try:
        stats = UserStats.objects.get(user=instance.user)
        if stats.list_like_count > 0:
            stats.list_like_count = F('list_like_count') - 1
            stats.save(update_fields=['list_like_count'])
    except UserStats.DoesNotExist:
        pass


# --- List modelindəki dəyişikliklərə əsasən UserStats-ı yeniləyən siqnallar ---

@receiver(post_save, sender=List)
def increment_lists_created(sender, instance, created, **kwargs):
    """
    List obyekti yaradıldıqda userstats-da lists_created sayını artırır.
    """
    if created:
        try:
            stats = UserStats.objects.get(user=instance.user)
            stats.lists_created = F('lists_created') + 1
            stats.save(update_fields=['lists_created'])
        except UserStats.DoesNotExist:
            UserStats.objects.create(user=instance.user, lists_created=1)


@receiver(post_delete, sender=List)
def decrement_lists_created(sender, instance, **kwargs):
    """
    List obyekti silindikdə userstats-da lists_created sayını azaldır.
    """
    try:
        stats = UserStats.objects.get(user=instance.user)
        if stats.lists_created > 0:
            stats.lists_created = F('lists_created') - 1
            stats.save(update_fields=['lists_created'])
    except UserStats.DoesNotExist:
        pass