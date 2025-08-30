from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MovieViewSet, GenreViewSet, PersonViewSet, MovieCastViewSet, MovieCrewViewSet

# DefaultRouter yaradıldı
router = DefaultRouter()

# Dəyişiklik: Movies, Genres, People üçün endpointlər saxlanılır
router.register(r'movies', MovieViewSet)
router.register(r'genres', GenreViewSet)
router.register(r'people', PersonViewSet)


urlpatterns = [
    path('', include(router.urls)),
]