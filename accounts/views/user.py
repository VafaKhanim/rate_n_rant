from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import MultiPartParser, FormParser
from drf_spectacular.utils import extend_schema, OpenApiRequest, OpenApiTypes, OpenApiResponse
from drf_spectacular.types import OpenApiTypes
from rest_framework.throttling import UserRateThrottle

from accounts.models import CustomUser, UserStats
from accounts.serializers.user import UserSerializer, AvatarUpdateSerializer, BioUpdateSerializer


from core.permissions import IsAdmin, IsOwnerOrAdminUser
from django.db.models import F


# Rate Limiting üçün xüsusi scope
class UserProfileThrottle(UserRateThrottle):
    scope = 'user_profile'


@extend_schema(tags=["Users"])
class UserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    lookup_field = "username"
    throttle_classes = [UserProfileThrottle]

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.IsAuthenticated(), IsAdmin()]
        elif self.action in {'partial_update', 'update', 'destroy'}:
            return [permissions.IsAuthenticated(), IsOwnerOrAdminUser()]
        elif self.action in {'me', 'set_avatar', 'set_bio', 'change_password'}:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    @extend_schema(
        summary="Yeni istifadəçi yarat",
        description="Yalnız admin tərəfindən istifadə olunur. Əgər 'admin' istifadəçisi yaradılırsa, yaradan istifadəçi superadmin olmalıdır.",
        request=UserSerializer,
        responses={
            201: UserSerializer,
            403: OpenApiResponse(description="İcazə yoxdur."),
            400: OpenApiResponse(description="Yanlış məlumat.")
        }
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        requested_role = serializer.validated_data.get('role', 'user')
        if requested_role == 'admin':
            if not (request.user.is_authenticated and request.user.is_superuser and request.user.role == 'admin'):
                raise PermissionDenied("Yalnız superadminlər yeni admin istifadəçi yarada bilər.")

        return super().create(request, *args, **kwargs)

    @extend_schema(
        summary="İstifadəçi siyahısını göstər",
        description="Admin, moderator və kurator bütün istifadəçiləri görə bilər. Digər istifadəçilər yalnız 'user' rollu istifadəçiləri görə bilər.",
        responses={200: UserSerializer(many=True)}
    )
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role in ['admin', 'moderator', 'curator']:
            return CustomUser.objects.all()
        return CustomUser.objects.filter(role='user')

    @extend_schema(
        summary="İstifadəçi məlumatlarını göstər (username ilə)",
        description="İstifadəçi profilini username ilə əldə edir. Profil baxış sayı statistikaya yazılır.",
        responses={
            200: UserSerializer,
            404: OpenApiResponse(description="İstifadəçi tapılmadı.")
        }
    )
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.role == 'user' and request.user != instance:
            user_stats, _ = UserStats.objects.get_or_create(user=instance)
            user_stats.profile_views = F('profile_views') + 1
            user_stats.save(update_fields=['profile_views'])

        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @extend_schema(
        summary="Hazırkı istifadəçinin məlumatları",
        description="Giriş etmiş istifadəçinin profil məlumatlarını göstərir.",
        responses={200: UserSerializer}
    )
    @action(detail=False, methods=['get'], url_path='me', url_name='me')
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @extend_schema(
        summary="Avatar yeniləmə",
        description="İstifadəçi yeni avatar yükləyir. Multipart formatında şəkil göndərilməlidir.",
        request=AvatarUpdateSerializer,
        responses={
            200: UserSerializer,
            400: OpenApiResponse(description="Şəkil göndərilməyib.")
        }
    )
    @action(
        detail=False,
        methods=['patch'],
        parser_classes=[MultiPartParser, FormParser],
        url_path='set-avatar',
        url_name='set-avatar'
    )
    def set_avatar(self, request):
        avatar = request.FILES.get('avatar')
        if not avatar:
            return Response({'detail': 'Şəkil göndərilməyib'}, status=status.HTTP_400_BAD_REQUEST)

        request.user.avatar = avatar
        request.user.save()
        return Response(self.get_serializer(request.user).data, status=status.HTTP_200_OK)

    @extend_schema(
        summary="Bio yeniləmə",
        description="Giriş etmiş istifadəçi öz profil bio sahəsini yeniləyir.",
        request=BioUpdateSerializer,
        responses={
            200: UserSerializer,
            400: OpenApiResponse(description="Bio göndərilməyib.")
        }
    )
    @action(detail=False, methods=['patch'], url_path='set-bio')
    def set_bio(self, request):
        bio = request.data.get('bio')
        if bio is None:
            return Response({'detail': 'Bio göndərilməyib'}, status=status.HTTP_400_BAD_REQUEST)

        request.user.bio = bio
        request.user.save()
        return Response(self.get_serializer(request.user).data, status=status.HTTP_200_OK)






