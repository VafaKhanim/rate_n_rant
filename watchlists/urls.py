from django.urls import path
from .views import WatchlistRetrieveUpdateDestroyAPIView

urlpatterns = [
    # İstifadəçinin öz izləmə siyahısını idarə etməsi üçün endpoint.
    # URL-də `id` olmadan işləyir, çünki hər istifadəçinin yalnız bir izləmə siyahısı var.
    # Bu endpoint `GET` (siyahını almaq), `PUT/PATCH` (yeniləmək) və `DELETE` (silmək) üçün istifadə olunur.
    path('', WatchlistRetrieveUpdateDestroyAPIView.as_view(), name='user-watchlist'),
]