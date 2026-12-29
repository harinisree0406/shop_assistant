from django.contrib import admin
from .models import Shop


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'type', 'distance', 'rating', 'is_active']
    list_filter = ['type', 'is_active']
    search_fields = ['name']