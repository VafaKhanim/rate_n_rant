from django.db.models.signals import post_save, post_delete, m2m_changed
from django.dispatch import receiver
from django.db.models import Count, Sum
from accounts.models import CustomUser, Follow, UserBadge, UserStats
from reviews.models import Review


def update_user_stats(user):
    if user.role != 'user':
        return

    user_stats, created = UserStats.objects.get_or_create(user=user)
    user_stats.review_count = Review.objects.filter(user=user).count()

    user_stats.followers_count = user.followers.count()
    user_stats.following_count = user.following.count()
    user_stats.badges_earned_count = user.badges.count()

    # İstifadəçinin öz rəylərinin toplam bəyənilmə sayının hesablanması
    # `annotate` ilə hər rəyin bəyənmə sayını hesablayıb, sonra `aggregate` ilə cəmləyirik.
    total_likes_on_reviews = Review.objects.filter(user=user).annotate(
        likes_count=Count('likes')
    ).aggregate(
        total_likes=Sum('likes_count')
    )['total_likes'] or 0

    user_stats.reviews_liked_count = total_likes_on_reviews or 0

    user_stats.save()


# --- CustomUser yaradıldıqda UserStats yarat ---
@receiver(post_save, sender=CustomUser)
def create_user_stats(sender, instance, created, **kwargs):
    if created and instance.role == 'user':
        UserStats.objects.create(user=instance)


# --- Review modelindəki dəyişikliklər üçün siqnal ---
@receiver(post_save, sender=Review)
@receiver(post_delete, sender=Review)
def update_review_stats(sender, instance, **kwargs):
    # Rəy yaradılanda və ya silinəndə rəy sahibinin statistikalarını yenilə
    update_user_stats(instance.user)


# --- Follow modelindəki dəyişikliklər üçün siqnal ---
@receiver(post_save, sender=Follow)
@receiver(post_delete, sender=Follow)
def update_follow_stats(sender, instance, **kwargs):
    update_user_stats(instance.follower)
    update_user_stats(instance.followed)


# --- Review.likes ManyToMany sahəsindəki dəyişikliklər üçün siqnal ---
@receiver(m2m_changed, sender=Review.likes.through)
def update_user_stats_on_like(sender, instance, action, **kwargs):
    # 'instance' bəyənmənin baş verdiyi Review obyektidir

    if action in ['post_add', 'post_remove', 'post_clear']:
        # Rəyin sahibinin statistikasını yenilə
        # (onun rəylərinin cəmi bəyənmə sayı dəyişəcək)
        update_user_stats(instance.user)


@receiver(post_save, sender=UserBadge)
@receiver(post_delete, sender=UserBadge)
def update_badges_count(sender, instance, **kwargs):
    user = instance.user
    if user.role == 'user':
        stats, created = UserStats.objects.get_or_create(user=user)
        stats.badges_earned_count = user.badges.count()
        stats.save()