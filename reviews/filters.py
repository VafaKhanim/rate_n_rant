import django_filters
from .models import Review


class ReviewFilter(django_filters.FilterSet):
    # İstifadəçi adına görə axtarış
    username = django_filters.CharFilter(field_name='user__username', lookup_expr='icontains')

    # Reytinq aralığına görə
    rating_gte = django_filters.NumberFilter(field_name='rating', lookup_expr='gte')
    rating_lte = django_filters.NumberFilter(field_name='rating', lookup_expr='lte')

    class Meta:
        model = Review
        fields = {
            'movie': ['exact'],  # Film ID-sinə görə
            'user': ['exact'],  # İstifadəçi ID-sinə görə
            'is_spoiler': ['exact'],
            'is_hidden': ['exact'],  # Gizlədilmiş rəylərə görə
            'created_at': ['gte', 'lte', 'gt', 'lt'],  # Tarix aralığına görə
        }