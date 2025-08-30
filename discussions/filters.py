import django_filters
from .models import Discussion


class DiscussionFilter(django_filters.FilterSet):
    # İstifadəçi adına görə axtarış
    username = django_filters.CharFilter(field_name='user__username', lookup_expr='icontains')

    # Başlığa görə axtarış (yalnız əsas müzakirələr üçün)
    title = django_filters.CharFilter(field_name='title', lookup_expr='icontains')

    class Meta:
        model = Discussion
        fields = {
            'movie': ['exact'],  # Film ID-sinə görə
            'parent': ['isnull'],  # Yalnız əsas müzakirələr (parent=None) və ya cavablar (parent__isnull=False)
            'is_spoiler': ['exact'],
            'locked': ['exact'],
            'violent': ['exact'],
            'created_at': ['gte', 'lte', 'gt', 'lt'],  # Tarix aralığına görə
        }