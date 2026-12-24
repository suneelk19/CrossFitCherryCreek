
from django.contrib import admin
from .models import FitnessProgress


@admin.register(FitnessProgress)
class FitnessProgressAdmin(admin.ModelAdmin):

    list_display = (
        'member',
        'recorded_date',
        'weight',
        'body_fat_percentage',
    )

    list_filter = ('recorded_date',)

    search_fields = (
        'member__username',
        'member__first_name',
        'member__last_name',
    )

    date_hierarchy = 'recorded_date'
