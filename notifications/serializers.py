from rest_framework import serializers
from .models import Notification
from accounts.serializers.user import UserSerializer

class NotificationSerializer(serializers.ModelSerializer):
    """
    Notification modeli için serializer, generic foreign key'i işler.
    """
    sender = UserSerializer(read_only=True)
    target_object_info = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = [
            'id', 'sender', 'verb', 'is_read', 'created_at',
            'target_object_info'
        ]
        read_only_fields = ['id', 'sender', 'verb', 'is_read', 'created_at', 'target_object_info']

    def get_target_object_info(self, obj):
        """
        Generic hedef nesneden ilgili bilgileri çıkarır.
        """
        if not obj.target:
            return None

        content_type_model = obj.target_content_type.model
        target = obj.target

        info = {
            'type': content_type_model,
            'id': target.id,
        }

        if content_type_model == 'list':
            info['name'] = target.name
        elif content_type_model == 'review':
            info['movie_title'] = target.movie.title
            info['text_snippet'] = target.review_text[:100] + '...' if len(target.review_text) > 100 else target.review_text
        elif content_type_model == 'discussion':
            info['title'] = target.title
            info['content_snippet'] = target.content[:100] + '...' if len(target.content) > 100 else target.content
        elif content_type_model == 'customuser':
            info['username'] = target.username

        return info