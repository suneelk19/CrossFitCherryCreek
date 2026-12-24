
from django.contrib import admin
from .models import Trainer


@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):

    list_display = (
        'trainer_name',
        'user',
        'email',
        'phone',
        'specialization',
        'experience_years',
        'is_active',
    )

    list_filter = ('specialization', 'is_active')

    search_fields = (
        'trainer_name',
        'user__username',
        'email',
        'phone',
        'specialization',
    )

    raw_id_fields = ('user',)

    list_editable = ('is_active',)
