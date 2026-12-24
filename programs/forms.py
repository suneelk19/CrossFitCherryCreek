from django import forms
from django.forms import inlineformset_factory
from .models import WorkoutPlan, WorkoutExercise


class WorkoutPlanForm(forms.ModelForm):

    class Meta:
        model = WorkoutPlan
        fields = [
            'title',
            'description',
            'program',
            'member',
            'difficulty',
            'duration_minutes',
            'scheduled_date',
            'is_active',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Full Body Strength Day A'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe the workout goals and warm-up...'}),
            'program': forms.Select(attrs={'class': 'form-select'}),
            'member': forms.Select(attrs={'class': 'form-select'}),
            'difficulty': forms.Select(attrs={'class': 'form-select'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': 5}),
            'scheduled_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class WorkoutExerciseForm(forms.ModelForm):

    class Meta:
        model = WorkoutExercise
        fields = ['order', 'exercise_name', 'sets', 'reps', 'rest_seconds', 'notes']
        widgets = {
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'exercise_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Back Squat'}),
            'sets': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'reps': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '8-10'}),
            'rest_seconds': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'placeholder': '60'}),
            'notes': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional cue'}),
        }


WorkoutExerciseFormSet = inlineformset_factory(
    WorkoutPlan,
    WorkoutExercise,
    form=WorkoutExerciseForm,
    extra=3,
    can_delete=True,
)

