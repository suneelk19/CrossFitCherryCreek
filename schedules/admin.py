from django.contrib import admin
from .models import ClassSchedule


@admin.register(ClassSchedule)
class ClassScheduleAdmin(admin.ModelAdmin):

    list_display = (
        'class_name',
        'program',
        'trainer',
        'instructor_name',
        'class_date',
        'start_time',
        'end_time',
        'capacity',
        'is_active',
    )

    list_filter = (
        'class_date',
        'program',
        'trainer',
        'is_active',
    )

    search_fields = (
        'class_name',
        'instructor_name',
        'trainer__trainer_name',
    )

    list_editable = ('is_active',)

    date_hierarchy = 'class_date'