from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Follow, Badge, UserBadge, UserStats


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('role', 'is_verified', 'is_activated', 'avatar', 'bio')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('role', 'is_verified', 'is_activated', 'avatar', 'bio')}),
    )
    list_display = (
        'username', 'email', 'role', 'is_verified', 'is_activated',
        'is_staff', 'is_active', 'date_joined'
    )
    list_filter = ('is_staff', 'is_active', 'role', 'is_verified', 'is_activated')
    search_fields = ('username', 'email')
    ordering = ('-date_joined',)



@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ('follower', 'followed', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('follower__username', 'followed__username')
    raw_id_fields = ('follower', 'followed')

@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'description', 'criteria')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')

@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'badge', 'created_at')
    list_filter = ('badge', 'created_at')
    search_fields = ('user__username', 'badge__name')
    raw_id_fields = ('user', 'badge')

@admin.register(UserStats)
class UserStatsAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'review_count', 'discussion_count', 'followers_count',
        'following_count', 'badges_earned_count', 'last_active'
    )
    list_filter = ('last_active', 'joined_at')
    search_fields = ('user__username',)
    raw_id_fields = ('user',)
    readonly_fields = (
        'total_activity', 'days_active', 'joined_at', 'last_active',
        'review_count', 'discussion_count', 'list_like_count', 'profile_views',
        'followers_count', 'following_count', 'lists_created', 'reviews_liked_count',
        'discussions_participated', 'watchlist_count', 'badges_earned_count'
    )