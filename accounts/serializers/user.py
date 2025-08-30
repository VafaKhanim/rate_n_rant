from rest_framework import serializers
from accounts.models import CustomUser


class UserSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = CustomUser
        fields = [
            'id', 'email', 'username', 'role', 'is_verified',
            'is_activated', 'avatar', 'avatar_url', 'bio', 'date_joined'
        ]
        read_only_fields = ('id', 'date_joined', 'avatar_url', 'avatar')

    def get_avatar_url(self, obj):
        return obj.get_avatar_url()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        user = request.user if request else None

        # Əgər istifadəçi autentifikasiya olunmayıbsa və ya adi istifadəçidirsə, bəzi məlumatları gizlət
        if not (user and user.is_authenticated and user.role in ['admin', 'moderator', 'curator']):
            if user and user == instance:
                pass
            else:
                data.pop('id', None)  # Başqasının profili üçün id-ni gizlət

            for field in ['email', 'role', 'is_activated', 'date_joined']:
                data.pop(field, None)

        return data

    def update(self, instance, validated_data):
        user = self.context['request'].user

        # `role` yalnız superadmin dəyişə bilər
        if 'role' in validated_data and not (user.role == 'admin' and user.is_superuser):
            validated_data.pop('role')

        # `is_verified` yalnız admin dəyişə bilər
        if 'is_verified' in validated_data and user.role != 'admin':
            validated_data.pop('is_verified')

        # Avatar sahəsini burada yeniləməyə icazə vermir
        if 'avatar' in validated_data:
            validated_data.pop('avatar')

        return super().update(instance, validated_data)


class AvatarUpdateSerializer(serializers.Serializer):
    avatar = serializers.ImageField()


class BioUpdateSerializer(serializers.Serializer):
    bio = serializers.CharField(required=True, max_length=500)
