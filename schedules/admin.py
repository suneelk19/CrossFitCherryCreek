
from django.contrib import admin
from django import forms

from .models import ClassSchedule


class ClassScheduleAdminForm(forms.ModelForm):

    class Meta:
        model = ClassSchedule
        fields = '__all__'

        widgets = {
            'start_time': forms.TimeInput(
                format='%H:%M',
                attrs={
                    'type': 'time',
                    'placeholder': '05:00',
                }
            ),
            'end_time': forms.TimeInput(
                format='%H:%M',
                attrs={
                    'type': 'time',
                    'placeholder': '06:00',
                }
            ),
        }


@admin.register(ClassSchedule)
class ClassScheduleAdmin(admin.ModelAdmin):

    form = ClassScheduleAdminForm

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
