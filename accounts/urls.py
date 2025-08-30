from django.urls import path, include
from accounts.views.auth import (
    UserRegistrationView,
    VerifyEmailView,
    LoginView,
    LogoutView,
    CustomTokenRefreshView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
)
from rest_framework.routers import DefaultRouter
from accounts.views.user import UserViewSet
from accounts.views.badge import BadgeViewSet, UserBadgeViewSet
from accounts.views.stats import UserStatsViewSet
from accounts.views.follow import FollowViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'badges', BadgeViewSet, basename='badge')
router.register(r'user-badges', UserBadgeViewSet, basename='user-badge')
router.register(r'user-stats', UserStatsViewSet, basename='user-stats')
router.register(r'follow', FollowViewSet, basename='follow')

urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='register'),
    path('verify-email/<uidb64>/<token>/', VerifyEmailView.as_view(), name='verify-email'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('token/refresh/', CustomTokenRefreshView.as_view(), name='token_refresh'),
    path('password/reset/', PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('password/reset-confirm/<uidb64>/<token>/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),


    path('', include(router.urls)),
]
