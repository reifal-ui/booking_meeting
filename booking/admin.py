from django.contrib import admin
from .models import Room, Booking

# Register your models here.

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'capacity', 'location', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'location']
    list_editable = ['is_active']

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['agenda', 'room', 'user', 'start_time', 'end_time', 'status']
    list_filter = ['status', 'room', 'start_time']
    search_fields = ['agenda', 'user__username', 'room__name']
    list_editable = ['status']
    date_hierarchy = 'start_time'