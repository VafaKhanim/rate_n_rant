from django.contrib import admin
from .models import List, ListLike

@admin.register(List)
class ListAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'is_private', 'is_curator_list', 'like_count', 'created_at') # Yeni sahə əlavə olundu
    list_filter = ('is_private', 'is_curator_list', 'created_at') # Yeni sahə əlavə olundu
    search_fields = ('name', 'description', 'user__username')
    filter_horizontal = ('movies',)

@admin.register(ListLike)
class ListLikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'list', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'list__name')
