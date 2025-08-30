from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle
from django.shortcuts import get_object_or_404
from .models import Watchlist
from .serializers import WatchlistSerializer
from core.permissions import IsOwner

class WatchlistUserThrottle(UserRateThrottle):
    scope = 'watchlist_user'

@extend_schema(
    summary="İstifadəçinin izləmə siyahısını əldə et, yenilə və ya sil",
    description=(
        "Aktiv istifadəçinin öz izləmə siyahısını əldə etmək, yeniləmək və ya silmək üçün endpoint. "
        "Yalnız siyahının sahibi bu əməliyyatları icra edə bilər."
    ),
    responses={
        200: WatchlistSerializer,
        404: OpenApiResponse(description="İzləmə siyahısı tapılmadı.")
    },
    tags=["Watchlists"]
)
class WatchlistRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    İstifadəçinin öz izləmə siyahısını əldə etmək, yeniləmək və silmək üçün endpoint.
    Yalnız izləmə siyahısının sahibi icazəlidir.
    """
    queryset = Watchlist.objects.all()
    serializer_class = WatchlistSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    throttle_classes = [WatchlistUserThrottle]
    lookup_field = 'pk'  # Əgər xüsusi olaraq dəyişməyibsə

    def get_object(self):
        obj = get_object_or_404(self.get_queryset(), user=self.request.user)
        self.check_object_permissions(self.request, obj)
        return obj

