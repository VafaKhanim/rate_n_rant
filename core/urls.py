from django.urls import path
from .views import SearchAPIView

urlpatterns = [
    # Ümumi axtarış üçün yeni bir yol
    path('search/', SearchAPIView.as_view(), name='global-search'),
    # Digər URL yolları buraya əlavə ediləcək
]