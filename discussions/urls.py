from django.urls import path
from .views import (
    DiscussionListCreateAPIView,
    DiscussionRetrieveUpdateDestroyAPIView,
    VoteCreateAPIView,
    ReportCreateAPIView,
    ReportListAPIView,
    ReportRetrieveUpdateAPIView,
    UserDiscussionsListAPIView,
)

urlpatterns = [
    # Müzakirələrin siyahısı və yaratmaq
    # movie_id query parametri ilə filterlənir: /api/discussions/?movie=1
    path('discussions/', DiscussionListCreateAPIView.as_view(), name='discussion-list-create'),

    # Müzakirəni almaq, yeniləmək və silmək
    path('discussions/<int:pk>/', DiscussionRetrieveUpdateDestroyAPIView.as_view(), name='discussion-retrieve-update-destroy'),

    # Müzakirəyə səs vermək
    path('discussions/<int:discussion_id>/vote/', VoteCreateAPIView.as_view(), name='discussion-vote'),

    # Müzakirəni hesabat etmək
    path('reports/', ReportCreateAPIView.as_view(), name='report-create'),

    # Moderatorlar üçün hesabatların siyahısı (yalnız gözləyənlər)
    path('reports/pending/', ReportListAPIView.as_view(), name='report-list-pending'),

    # Moderatorlar üçün hesabatı yeniləmək
    path('reports/<int:pk>/', ReportRetrieveUpdateAPIView.as_view(), name='report-retrieve-update'),

    # İstifadəçinin bütün müzakirələrini siyahılamaq (username ilə)
    path('<str:username>/discussions/', UserDiscussionsListAPIView.as_view(), name='user-discussions-list'),
]