from rest_framework import serializers
from accounts.models import Follow, CustomUser

class FollowSerializer(serializers.ModelSerializer):
    follower_username = serializers.CharField(source='follower.username', read_only=True)
    followed = serializers.SlugRelatedField(
        queryset=CustomUser.objects.filter(role='user'),
        slug_field='username'
    )
    followed_username = serializers.CharField(source='followed.username', read_only=True)

    class Meta:
        model = Follow
        fields = ['id', 'follower', 'follower_username', 'followed', 'followed_username', 'created_at']
        read_only_fields = ['id', 'follower', 'follower_username', 'created_at']

