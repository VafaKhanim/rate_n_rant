from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from django.shortcuts import get_object_or_404
from accounts.models import Follow
from accounts.serializers.follow import FollowSerializer


@extend_schema(tags=["Follow"])
class FollowViewSet(viewsets.ModelViewSet):
    """
    İstifadəçilər arasında izləmə funksionallığını təmin edir.
    """
    queryset = Follow.objects.all()
    serializer_class = FollowSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        username = self.request.query_params.get('username')
        if self.request.user.role == 'admin':
            if username:
                return Follow.objects.filter(follower__username=username)
            return Follow.objects.all()
        else:
            if username:
                if username == self.request.user.username:
                    return Follow.objects.filter(follower=self.request.user)
                else:
                    return Follow.objects.none()
            return Follow.objects.filter(follower=self.request.user)

    def perform_create(self, serializer):
        serializer.save(follower=self.request.user)

    @extend_schema(
        summary="İzləmə əlaqəsini sil",
        description="İstifadəçi yalnız öz yaratdığı izləmə əlaqələrini silə bilər. Adminlər bütün əlaqələri silə bilər.",
        responses={204: OpenApiResponse(description="Uğurla silindi"), 403: OpenApiResponse(description="İcazə yoxdur")}
    )
    def destroy(self, request, *args, **kwargs):
        follow = self.get_object()
        if follow.follower != request.user and request.user.role != 'admin':
            return Response({'detail': 'Siz yalnız öz əlaqələrinizi silə bilərsiniz.'}, status=403)
        return super().destroy(request, *args, **kwargs)

    @extend_schema(
        summary="İzlədiklərimi göstər",
        description="Verilmiş istifadəçinin (və ya cari istifadəçinin) izlədiyi şəxsləri qaytarır. Adminlər istənilən istifadəçiyə baxa bilər.",
        parameters=[
            OpenApiParameter(name="username", description="İstifadəçi adı (optional)", required=False, type=str)
        ],
        responses={200: FollowSerializer(many=True)}
    )
    @action(detail=False, methods=["get"], url_path="followings")
    def followings(self, request):
        username = request.query_params.get("username")
        if username:
            if request.user.role == 'admin' or username == request.user.username:
                queryset = Follow.objects.filter(follower__username=username)
            else:
                return Response([], status=200)
        else:
            queryset = Follow.objects.filter(follower=request.user)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @extend_schema(
        summary="İzləyənləri göstər",
        description="Verilmiş istifadəçini (və ya cari istifadəçini) izləyən şəxsləri qaytarır. Adminlər istənilən istifadəçiyə baxa bilər.",
        parameters=[
            OpenApiParameter(name="username", description="İstifadəçi adı (optional)", required=False, type=str)
        ],
        responses={200: FollowSerializer(many=True)}
    )
    @action(detail=False, methods=["get"], url_path="followers")
    def followers(self, request):
        username = request.query_params.get("username")
        if username:
            if request.user.role == 'admin' or username == request.user.username:
                queryset = Follow.objects.filter(followed__username=username)
            else:
                return Response([], status=200)
        else:
            queryset = Follow.objects.filter(followed=request.user)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
#BURDA TESTLERE EHTIYAC VAR!!!!!!!!
#UNUTMA!!!!!!!