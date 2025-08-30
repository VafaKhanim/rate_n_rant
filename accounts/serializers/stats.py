from rest_framework import serializers
from accounts.models import UserStats


class UserStatsSerializer(serializers.ModelSerializer):
    total_activity = serializers.IntegerField(read_only=True)
    days_active = serializers.IntegerField(read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = UserStats
        fields = [
            'user_username', 'review_count', 'discussion_count', 'list_like_count',
            'profile_views', 'followers_count', 'following_count',
            'lists_created', 'reviews_liked_count', 'discussions_participated',
            'watchlist_count', 'badges_earned_count', 'last_active', 'joined_at',
            'total_activity', 'days_active'
        ]
