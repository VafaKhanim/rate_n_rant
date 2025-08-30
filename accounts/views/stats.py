from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from accounts.models import UserStats, CustomUser  # CustomUser import edildi
from accounts.serializers.stats import UserStatsSerializer
from rest_framework.exceptions import PermissionDenied
from core.permissions import IsAdmin  # IsAdmin import edildi
from django.db.models import F  # F ifadəsi import edildi


@extend_schema(tags=["User Stats"])
class UserStatsViewSet(viewsets.ReadOnlyModelViewSet):
    """
    İstifadəçi statistikası:
    - `me/`: Giriş etmiş istifadəçinin stats-larını göstərir.
    - `by-username/`: İstəyə əsasən `username` ilə başqa istifadəçilərin stats-larını göstərir (yalnız admin üçün).
    - Admin bütün stats-lara baxa bilər (`list`, `retrieve`).
    """
    serializer_class = UserStatsSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in {'retrieve', 'by_username'}:
            return [permissions.IsAuthenticated(), IsAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role == 'admin':
            return UserStats.objects.all()
        return UserStats.objects.filter(user=user)

    @extend_schema(
        summary="Öz statistikalarını göstər",
        description="Giriş etmiş istifadəçiyə aid olan statistik məlumatları göstərir.",
        responses={200: UserStatsSerializer}
    )
    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request):
        stats = get_object_or_404(UserStats, user=request.user)
        serializer = self.get_serializer(stats)
        return Response(serializer.data)

    @extend_schema(
        summary="İstifadəçi adı ilə statistikaya bax",
        description=(
            "Verilmiş `username`-ə uyğun istifadəçinin statistik məlumatlarını qaytarır. "
            "Yalnız admin tərəfindən istifadə edilə bilər. Əgər sorğunu edən istifadəçi adi userdirsə, "
            "yalnız öz `username`-i ilə nəticə ala bilər."
        ),
        parameters=[
            OpenApiParameter(
                name='username',
                type=str,
                required=True,
                location=OpenApiParameter.QUERY,
                description='Stats göstərmək istədiyiniz istifadəçi adı'
            )
        ],
        responses={
            200: UserStatsSerializer,
            400: OpenApiResponse(description="username parametri tələb olunur."),
            403: OpenApiResponse(description="İcazə yoxdur."),
            404: OpenApiResponse(description="İstifadəçi və ya statistikası tapılmadı.")
        }
    )
    @action(detail=False, methods=["get"], url_path="by-username")
    def by_username(self, request):
        username = request.query_params.get("username")
        if not username:
            return Response({"detail": "username parametri tələb olunur"}, status=status.HTTP_400_BAD_REQUEST)

        target_user = get_object_or_404(CustomUser, username=username)
        stats = get_object_or_404(UserStats, user=target_user)

        if target_user.role == 'user' and request.user != target_user:
            stats.profile_views = F('profile_views') + 1
            stats.save(update_fields=['profile_views'])

        serializer = self.get_serializer(stats)
        return Response(serializer.data)

    @extend_schema(
        summary="ID ilə istifadəçi stats-ına bax",
        description="Stats ID-sinə görə istifadəçi statistik məlumatını göstərir. Yalnız admin icazəlidir.",
        responses={
            200: UserStatsSerializer,
            403: OpenApiResponse(description="Yalnız adminlər bu əməliyyatı icra edə bilər."),
            404: OpenApiResponse(description="Stats tapılmadı.")
        }
    )
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.user.role == 'user' and request.user != instance.user:
            instance.profile_views = F('profile_views') + 1
            instance.save(update_fields=['profile_views'])

        serializer = self.get_serializer(instance)
        return Response(serializer.data)