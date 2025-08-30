from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from accounts.models import CustomUser


class Notification(models.Model):
    """
    Model for user notifications.
    It uses a GenericForeignKey to link to any model in the project.
    """
    VERB_CHOICES = [
        ('liked', 'liked'),
        ('commented', 'commented on'),
        ('replied', 'replied to'),
        ('followed', 'followed'),
        ('created_list', 'created a list'),
        ('rated', 'rated'),
    ]

    # The user who receives the notification
    recipient = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='notifications',
        help_text="The user who will receive the notification."
    )
    # The user who initiated the action
    sender = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        related_name='sent_notifications',
        null=True,
        blank=True,
        help_text="The user who triggered the notification."
    )

    # The action verb
    verb = models.CharField(
        max_length=50,
        choices=VERB_CHOICES,
        help_text="The action that triggered the notification."
    )

    # GenericForeignKey to the target object of the action (e.g., a List, a Review)
    target_content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE
    )
    target_object_id = models.PositiveIntegerField()
    target = GenericForeignKey('target_content_type', 'target_object_id')

    # Status of the notification
    is_read = models.BooleanField(default=False)

    # Timestamp of creation
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"

    def __str__(self):
        if self.sender:
            return f"{self.recipient.username} - {self.sender.username} {self.verb} {self.target}"
        return f"{self.recipient.username} - System {self.verb} {self.target}"

