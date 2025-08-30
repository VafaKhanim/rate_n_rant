from rest_framework import serializers
from accounts.models import Badge, UserBadge


class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = ['id', 'name', 'description', 'icon', 'criteria', 'is_active']
        read_only_fields = ['id']


class UserBadgeSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer(read_only=True)
    # user sahəsini əlavə edirik, amma xüsusi serializer kimi, admin üçün tam, digərləri üçün məhdudlaşdırılmış
    user = serializers.SerializerMethodField()

    class Meta:
        model = UserBadge
        fields = ['id', 'user', 'badge', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_user(self, obj):
        request = self.context.get('request')
        user = request.user if request else None


        if user and getattr(user, 'role', None) == 'admin':
            return {
                'id': obj.user.id,
                'username': obj.user.username,
                'email': obj.user.email,
                # lazım olsa əlavə sahələr bura
            }

        return {
            'username': obj.user.username, # Digər istifadəçilərə sadəcə username göstərilir
        }
