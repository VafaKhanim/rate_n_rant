from django.urls import path
from .views import NotificationListAPIView, NotificationMarkAsReadAPIView, UnreadNotificationCountAPIView

urlpatterns = [
    path('', NotificationListAPIView.as_view(), name='notification-list'),
    path('mark-all-read/', NotificationMarkAsReadAPIView.as_view(), name='notification-mark-all-read'),
    path('<int:pk>/mark-read/', NotificationMarkAsReadAPIView.as_view(), name='notification-mark-read'),
    path('unread-count/', UnreadNotificationCountAPIView.as_view(), name='unread-notification-count'),
]