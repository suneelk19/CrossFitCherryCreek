
from django.contrib import admin
from .models import FitnessProgram, WorkoutPlan, WorkoutExercise


@admin.register(FitnessProgram)
class FitnessProgramAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'duration_weeks',
        'difficulty',
        'is_active',
        'created_at',
    )

    list_filter = ('difficulty', 'is_active')

    search_fields = ('title', 'description')

    list_editable = ('is_active',)


class WorkoutExerciseInline(admin.TabularInline):
    model = WorkoutExercise
    extra = 2
    fields = ('order', 'exercise_name', 'sets', 'reps', 'rest_seconds', 'notes')


@admin.register(WorkoutPlan)
class WorkoutPlanAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'program',
        'trainer',
        'member',
        'difficulty',
        'duration_minutes',
        'scheduled_date',
        'is_active',
    )

    list_filter = ('difficulty', 'is_active', 'program', 'trainer')

    search_fields = ('title', 'description', 'member__username', 'trainer__trainer_name')

    raw_id_fields = ('member',)

    inlines = [WorkoutExerciseInline]
