from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReviewViewSet, ModeratorReviewViewSet, UserReviewsListAPIView # Yeni View import edildi

router = DefaultRouter()
# Rəylər üçün əsas endpoint: /api/reviews/
# movie_id query parametri ilə filtrlənir: /api/reviews/?movie=1
router.register(r'reviews', ReviewViewSet, basename='review')

# Moderatorlar üçün bütün rəylər (Qlobal URL-lər)
# Misal: /api/moderator-reviews/
# Misal: /api/moderator-reviews/5/
router.register(r'moderator-reviews', ModeratorReviewViewSet, basename='moderator-review')

urlpatterns = [
    path('', include(router.urls)),
    # İstifadəçinin bütün rəylərini siyahılamaq (username ilə)
    path('<str:username>/reviews/', UserReviewsListAPIView.as_view(), name='user-reviews-list'),
]