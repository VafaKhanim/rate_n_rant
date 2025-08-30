from rest_framework import serializers
from .models import Discussion, Vote, Report
from django.db.models import Count, Sum, Case, When, IntegerField


class DiscussionSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    replies = serializers.SerializerMethodField()

    # Səsvermə saylarını göstərmək üçün yeni sahələr
    upvotes = serializers.SerializerMethodField()
    downvotes = serializers.SerializerMethodField()
    total_votes = serializers.SerializerMethodField()

    class Meta:
        model = Discussion
        fields = [
            'id', 'movie', 'parent', 'title', 'content', 'is_spoiler',
            'locked', 'violent', 'created_at', 'username', 'replies',
            'upvotes', 'downvotes', 'total_votes'
        ]
        read_only_fields = ['id', 'created_at', 'username', 'replies', 'upvotes', 'downvotes', 'total_votes']

    def get_replies(self, obj):
        # Yalnız əsas müzakirələr üçün cavabları göstər
        if obj.parent is None:
            # Cavabları da səs sayına görə sırala
            replies = obj.replies.annotate(
                upvotes_count=Count(Case(When(votes__vote_type=1, then=1), output_field=IntegerField())),
                downvotes_count=Count(Case(When(votes__vote_type=-1, then=1), output_field=IntegerField()))
            ).order_by('-upvotes_count', '-created_at')  # Upvote sayına görə və sonra yaradılma tarixinə görə sırala
            return DiscussionSerializer(replies, many=True, context=self.context).data
        return None

    def get_upvotes(self, obj):
        return obj.votes.filter(vote_type=1).count()

    def get_downvotes(self, obj):
        return obj.votes.filter(vote_type=-1).count()

    def get_total_votes(self, obj):
        return obj.votes.aggregate(total=Sum('vote_type'))['total'] or 0

    def validate(self, data):
        # Əsas müzakirə üçün başlığın tələb olunması
        if not data.get('parent') and not data.get('title'):
            raise serializers.ValidationError("Əsas müzakirələr üçün 'title' sahəsi tələb olunur.")
        # Cavablar üçün başlığa icazə verilmir
        if data.get('parent') and data.get('title'):
            raise serializers.ValidationError("Cavablar üçün 'title' sahəsinə icazə verilmir.")
        return data


# Yeni Serializer: Səsvermə
class VoteSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Vote
        fields = ['id', 'discussion', 'vote_type', 'created_at', 'username']
        read_only_fields = ['id', 'created_at', 'username']


# Yeni Serializer: Hesabat
class ReportSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    discussion_id = serializers.PrimaryKeyRelatedField(queryset=Discussion.objects.all(), source='discussion', write_only=True)

    class Meta:
        model = Report
        fields = ['id', 'discussion_id', 'reason', 'status', 'created_at', 'username', 'resolved_at', 'resolved_by']
        read_only_fields = ['id', 'created_at', 'username', 'status', 'resolved_at', 'resolved_by']
