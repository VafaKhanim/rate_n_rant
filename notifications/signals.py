from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from django.db import transaction

# Import the Notification model
from .models import Notification

# Import models from other apps that will trigger notifications
from accounts.models import Follow, CustomUser
from lists.models import List, ListLike
from discussions.models import Discussion
from reviews.models import Review


# --- 1. Watchlist və List yaratma bildirişi ---
# Bu hissə dəyişməyib
@receiver(post_save, sender=List)
def notify_list_creation(sender, instance, created, **kwargs):
    if created:
        recipient = instance.user
        sender_user = instance.user
        verb = 'created_list'
        target = instance
        # İşlək qeydiyyatı yalnız əsas əməliyyat bitdikdən sonra həyata keçirir
        transaction.on_commit(lambda: Notification.objects.create(
            recipient=recipient,
            sender=sender_user,
            verb=verb,
            target=target
        ))


# --- 2. List bəyənmə bildirişi ---
# Bu hissə dəyişməyib
@receiver(post_save, sender=ListLike)
def notify_list_like(sender, instance, created, **kwargs):
    if created:
        recipient = instance.list.user
        sender_user = instance.user
        verb = 'liked'
        target = instance.list
        # Öz listini bəyənəndə bildiriş göndərmirik
        if recipient != sender_user:
            transaction.on_commit(lambda: Notification.objects.create(
                recipient=recipient,
                sender=sender_user,
                verb=verb,
                target=target
            ))


# --- 3. İzləmə (Follow) bildirişi ---
# Bu hissə dəyişməyib
@receiver(post_save, sender=Follow)
def notify_new_follower(sender, instance, created, **kwargs):
    if created:
        recipient = instance.followed
        sender_user = instance.follower
        verb = 'followed'
        target = instance.follower  # Bildiriş hədəfi izləyən istifadəçidir
        if recipient != sender_user:
            transaction.on_commit(lambda: Notification.objects.create(
                recipient=recipient,
                sender=sender_user,
                verb=verb,
                target=target
            ))


# --- 4. Review bəyənmə bildirişi (m2m_changed ilə) ---
# Review modelində ManyToManyField vasitəsilə bəyənmələri izləyirik
@receiver(m2m_changed, sender=Review.likes.through)
def notify_review_like(sender, instance, action, pk_set, **kwargs):
    """
    Rəy bəyəniləndə (Many-to-Many əlaqə dəyişdikdə) bildiriş yaradır.
    """
    # 'post_add' action-u yoxlayırıq, bu o deməkdir ki, yeni bir 'like' əlavə olunub
    if action == 'post_add':
        for liked_user_id in pk_set:
            liked_user = CustomUser.objects.get(pk=liked_user_id)
            recipient = instance.user
            sender_user = liked_user

            # Rəyi özü bəyənəndə bildiriş göndərmirik
            if recipient != sender_user:
                verb = 'liked'
                target = instance
                transaction.on_commit(lambda: Notification.objects.create(
                    recipient=recipient,
                    sender=sender_user,
                    verb=verb,
                    target=target
                ))


# --- 5. Şərh bildirişi (Discussion üçün) ---
# Burada sender Discussion modelidir
@receiver(post_save, sender=Discussion)
def notify_discussion_interaction(sender, instance, created, **kwargs):
    if not created:
        return  # Yalnız yeni yaradıldıqda reaksiya verir

    sender_user = instance.user
    parent = instance.parent

    if not parent:
        return  # Top-level discussion-a bildiriş getməsin

    # 1. Əgər parent.parent None-dursa, bu deməkdir ki, top-level discussion-a birbaşa commentdir
    if parent.parent is None:
        recipient = parent.user
        verb = 'commented'
    else:
        # Əgər parent.parent varsa, bu bir comment-ə reply-dir
        recipient = parent.user
        verb = 'replied'

    # Göndərən və alan eyni şəxsdirsə, bildiriş göndərməyə ehtiyac yoxdur
    if recipient == sender_user:
        return

    transaction.on_commit(lambda: Notification.objects.create(
        recipient=recipient,
        sender=sender_user,
        verb=verb,
        target=instance
    ))

