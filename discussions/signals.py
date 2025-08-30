# discussions/signals.py
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db.models import Count, Q
from .models import Discussion
from accounts.models import UserStats # UserStats modelinin accounts tətbiqində olduğunu fərz edirik
from accounts.signals import update_user_stats # Yeni: update_user_stats funksiyasını import et


@receiver(post_save, sender=Discussion)
def update_discussion_stats_on_save(sender, instance, created, **kwargs):
    """
    Müzakirə (Discussion) obyekti yaradıldıqda və ya yeniləndikdə istifadəçi statistikalarını yeniləyir.
    """
    user = instance.user
    if user.role == 'user': # Yalnız adi istifadəçilər üçün
        user_stats, created = UserStats.objects.get_or_create(user=user)
        user_stats.discussion_count = Discussion.objects.filter(user=user, parent__isnull=True).count()
        user_stats.discussions_participated = Discussion.objects.filter(user=user).count()
        user_stats.save() # Bu, assign_badges_to_user funksiyasını da işə salacaq
    # Alternativ olaraq, update_user_stats(user) çağırıla bilər, lakin bu, bütün statistikaları yeniləyəcək.
    # Əgər yalnız discussion statistikalarını yeniləmək lazımdırsa, mövcud kod daha spesifikdir.
    # Lakin, əgər `update_user_stats` funksiyası daha ümumi olaraq bütün stats-ları yeniləyirsə,
    # onda burada sadəcə `update_user_stats(user)` çağırmaq daha təmiz olar.
    # Mən accounts/signals.py-dəki `update_user_stats` funksiyasını bütün sahələri yeniləyəcək şəkildə yazdığım üçün
    # burada da onu çağırmaq daha məqsədəuyğundur.
    update_user_stats(user)


@receiver(post_delete, sender=Discussion)
def update_discussion_stats_on_delete(sender, instance, **kwargs):
    """
    Müzakirə (Discussion) obyekti silindikdə istifadəçi statistikalarını yeniləyir.
    """
    user = instance.user
    update_user_stats(user) # update_user_stats funksiyasını çağır