from django import forms
from .models import MemberProfile


class MemberProfileForm(forms.ModelForm):

    class Meta:
        model = MemberProfile

        fields = [
            'phone',
            'date_of_birth',
            'gender',
            'address',
            'emergency_contact',
        ]

        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'auth-input',
                'placeholder': 'Enter phone number'
            }),

            'date_of_birth': forms.DateInput(attrs={
                'class': 'auth-input',
                'type': 'date'
            }),

            'gender': forms.Select(attrs={
                'class': 'auth-input'
            }),

            'address': forms.Textarea(attrs={
                'class': 'auth-input',
                'rows': 3,
                'placeholder': 'Enter your address'
            }),

            'emergency_contact': forms.TextInput(attrs={
                'class': 'auth-input',
                'placeholder': 'Enter emergency contact number'
            }),
        }