from django.contrib import admin
from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):

    list_display = (
        'member',
        'class_schedule',
        'status',
        'booking_date',
    )

    list_filter = (
        'status',
        'booking_date',
    )

    search_fields = (
        'member__username',
        'class_schedule__class_name',
    )

    list_editable = ('status',)

    readonly_fields = (
        'booking_date',
        'updated_at',
    )