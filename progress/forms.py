from django import forms
from .models import FitnessProgress


class FitnessProgressForm(forms.ModelForm):

    class Meta:
        model = FitnessProgress

        fields = [
            'recorded_date',
            'weight',
            'body_fat_percentage',
            'notes',
        ]

        widgets = {
            'recorded_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),

            'weight': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter weight in kg',
                    'step': '0.01',
                    'min': '1',
                    'max': '500',
                }
            ),

            'body_fat_percentage': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter body fat percentage',
                    'step': '0.01',
                    'min': '1',
                    'max': '75',
                }
            ),

            'notes': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'Write your fitness progress notes...'
                }
            ),
        }
