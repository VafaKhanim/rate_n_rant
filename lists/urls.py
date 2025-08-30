from django.urls import path
from .views import (
    ListListCreateAPIView,
    ListRetrieveUpdateDestroyAPIView,
    ListLikeAPIView,
    LikedListsListAPIView,
    RecommendationListsAPIView,  # Yeni əlavə olundu
)

urlpatterns = [
    path('', ListListCreateAPIView.as_view(), name='list-list-create'),
    path('<int:pk>/', ListRetrieveUpdateDestroyAPIView.as_view(), name='list-retrieve-update-destroy'),
    path('<int:pk>/like/', ListLikeAPIView.as_view(), name='list-like'),
    path('liked/', LikedListsListAPIView.as_view(), name='liked-lists-list'),

    # Yeni: Tövsiyə olunan listlər üçün endpoint
    path('recommendations/', RecommendationListsAPIView.as_view(), name='recommendation-lists'),
]
