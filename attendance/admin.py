
from django.contrib import admin
from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):

    list_display = (
        'member',
        'class_schedule',
        'attendance_date',
        'check_in_time',
        'status',
        'marked_by',
    )

    list_filter = (
        'attendance_date',
        'status',
        'class_schedule',
    )

    search_fields = (
        'member__username',
        'member__first_name',
        'member__last_name',
        'class_schedule__class_name',
    )

    list_editable = ('status',)

    date_hierarchy = 'attendance_date'
