from rest_framework import serializers
from .models import Review
# from titles.models import Movie  # əgər ayrıca appdirsə
from accounts.serializers.user import UserSerializer  # CustomUser üçün UserSerializer-i import et


class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    like_count = serializers.IntegerField(read_only=True)

    # Cari istifadəçinin bu rəyi bəyənib-bəyənmədiyini göstərir
    has_liked = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = [
            'id', 'user', 'movie', 'rating', 'review_text', 'is_spoiler',
            'is_hidden', 'like_count', 'has_liked', 'created_at'
        ]
        # 'movie' də read_only edildi, çünki rəy yaradıldıqdan sonra filmi dəyişmək məntiqli deyil
        read_only_fields = ['id', 'user', 'movie', 'like_count', 'has_liked', 'created_at', 'is_hidden']

    def get_has_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(id=request.user.id).exists()
        return False


class ReviewCreateUpdateSerializer(serializers.ModelSerializer):
    # Rəy yaratmaq və yeniləmək üçün istifadə olunur
    class Meta:
        model = Review
        # 'movie' sahəsi indi request body-dən gələcək
        fields = ['movie', 'rating', 'review_text', 'is_spoiler']
        # 'movie' yalnız yaratma zamanı tələb olunur, yeniləmə zamanı dəyişdirilə bilməz
        extra_kwargs = {
            'movie': {'required': False}
        }

    def validate(self, data):
        # Yaratma zamanı `movie` sahəsi mütləq olmalıdır
        if self.instance is None and 'movie' not in data:
            raise serializers.ValidationError({"movie": "Bu sahə tələb olunur."})
        return data
