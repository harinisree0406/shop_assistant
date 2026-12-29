from django.contrib import admin
from .models import Booking, Item


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['shop', 'item', 'quantity', 'name', 'date', 'time', 'status']
    list_editable = ['status']
    list_filter = ['status', 'shop']


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['shop', 'name', 'price']
    list_editable = ['price']