from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import MultiPartParser, FormParser

from accounts.models import Badge, UserBadge, CustomUser
from accounts.serializers.badge import BadgeSerializer, UserBadgeSerializer
from accounts.utils import assign_badges_to_user  # Bu funksiyanın mövcud olduğunu fərz edirik
from core.permissions import IsAdmin  # Yeni: IsAdmin import edildi

from drf_spectacular.utils import extend_schema, inline_serializer, OpenApiParameter
from rest_framework import serializers


class BadgeViewSet(viewsets.ModelViewSet):
    queryset = Badge.objects.all()
    serializer_class = BadgeSerializer
    parser_classes = [MultiPartParser, FormParser]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsAdmin()]
        return [permissions.AllowAny()]

    @extend_schema(
        request=inline_serializer(
            name="BadgeUpload",
            fields={
                'name': serializers.CharField(),
                'description': serializers.CharField(required=False),
                'criteria': serializers.JSONField(),
                'is_active': serializers.BooleanField(),
                'icon': serializers.FileField(),
            }
        ),
        responses=BadgeSerializer,
        description="Yeni bir badge (nişan) yaradır.",
        tags=["Badge"]
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(description="Mövcud bütün badge-ləri (nişanları) siyahılayır.", tags=["Badge"])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(description="Verilən ID-yə uyğun badge-in detalları.", tags=["Badge"])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(description="Verilən ID-yə uyğun badge məlumatlarını tam yeniləyir.", tags=["Badge"])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(description="Verilən ID-yə uyğun badge məlumatlarını qismən yeniləyir.", tags=["Badge"])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(description="Verilən ID-yə uyğun badge-i silir.", tags=["Badge"])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class UserBadgeViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UserBadgeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        username = self.request.query_params.get('username')
        user = self.request.user

        if username:
            try:
                target_user = CustomUser.objects.get(username=username)
                return UserBadge.objects.filter(user=target_user)
            except CustomUser.DoesNotExist:
                return UserBadge.objects.none()

        return UserBadge.objects.filter(user=user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    @extend_schema(
        description="İstifadəçinin badge-lərini göstərir. Əgər `username` verilməzsə, cari istifadəçinin badge-ləri qaytarılır.",
        parameters=[
            OpenApiParameter(
                name="username",
                description="Badge-ləri göstərmək istədiyiniz istifadəçi adı (optional)",
                required=False,
                type=str,
            )
        ],
        tags=["Badge"]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "integer", "example": 5},
                    "badge_id": {"type": "integer", "example": 2}
                },
                "required": ["user_id", "badge_id"]
            }
        },
        responses={
            201: UserBadgeSerializer,
            400: {
                "description": "Xəta",
                "content": {"application/json": {"example": {"detail": "user_id və badge_id tələb olunur və ya badge artıq var"}}}
            },
            403: {
                "description": "İcazə yoxdur",
                "content": {"application/json": {"example": {"detail": "Yalnız adminlər istifadəçiyə badge verə bilər."}}}
            },
            404: {
                "description": "Tapılmadı",
                "content": {"application/json": {"example": {"detail": "İstifadəçi və ya Badge tapılmadı"}}}
            },
        },
        description="Admin tərəfindən istifadəçiyə badge (nişan) təyin edir.",
        tags=["Badge"]
    )
    @action(detail=False, methods=['post'], url_path='assign')
    def assign_badge(self, request):
        if not (request.user.is_authenticated and request.user.role == 'admin'):
            raise PermissionDenied("Yalnız adminlər istifadəçiyə badge verə bilər.")

        user_id = request.data.get('user_id')
        badge_id = request.data.get('badge_id')

        if not user_id or not badge_id:
            return Response({'detail': 'user_id və badge_id tələb olunur'}, status=400)

        try:
            user_to_assign = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            return Response({'detail': 'İstifadəçi tapılmadı'}, status=404)

        try:
            badge = Badge.objects.get(id=badge_id)
        except Badge.DoesNotExist:
            return Response({'detail': 'Badge tapılmadı'}, status=404)

        if UserBadge.objects.filter(user=user_to_assign, badge=badge).exists():
            return Response({'detail': 'Bu istifadəçidə artıq bu badge var'}, status=400)

        user_badge = UserBadge.objects.create(user=user_to_assign, badge=badge)
        serializer = self.get_serializer(user_badge)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "integer", "example": 5},
                    "badge_id": {"type": "integer", "example": 2}
                },
                "required": ["user_id", "badge_id"]
            }
        },
        responses={
            204: {"description": "Badge uğurla ləğv edildi"},
            400: {
                "description": "Xəta",
                "content": {"application/json": {"example": {"detail": "user_id və badge_id tələb olunur"}}}
            },
            403: {
                "description": "İcazə yoxdur",
                "content": {"application/json": {"example": {"detail": "Yalnız adminlər istifadəçidən badge ləğv edə bilər."}}}
            },
            404: {
                "description": "Tapılmadı",
                "content": {"application/json": {"example": {"detail": "Bu istifadəçidə bu badge tapılmadı"}}}
            },
        },
        description="Admin tərəfindən istifadəçidən badge-i ləğv edir (çıxarır).",
        tags=["Badge"]
    )
    @action(detail=False, methods=['post'], url_path='unassign')
    def unassign_badge(self, request):
        if not (request.user.is_authenticated and request.user.role == 'admin'):
            raise PermissionDenied("Yalnız adminlər istifadəçidən badge ləğv edə bilər.")

        user_id = request.data.get('user_id')
        badge_id = request.data.get('badge_id')

        if not user_id or not badge_id:
            return Response({'detail': 'user_id və badge_id tələb olunur'}, status=400)

        try:
            user_badge = UserBadge.objects.get(user_id=user_id, badge_id=badge_id)
            user_badge.delete()
            return Response({'detail': 'Badge uğurla ləğv edildi'}, status=status.HTTP_204_NO_CONTENT)
        except UserBadge.DoesNotExist:
            return Response({'detail': 'Bu istifadəçidə bu badge tapılmadı'}, status=404)

    @extend_schema(exclude=True)
    def retrieve(self, request, *args, **kwargs):
        return Response({"detail": "Bu əməliyyat mövcud deyil."}, status=405)



