from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Booking


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )

class BookingForm(forms.ModelForm):
    # Override supaya bisa parsing format HTML5 datetime-local
    start_time = forms.DateTimeField(
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(
            attrs={'class': 'form-control', 'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M'
        )
    )
    end_time = forms.DateTimeField(
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(
            attrs={'class': 'form-control', 'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M'
        )
    )

    class Meta:
        model = Booking
        fields = ['agenda', 'start_time', 'end_time', 'notes']

        widgets = {
            'agenda': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Contoh: Meeting Mingguan Tim IT'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Catatan tambahan (opsional)',
                'rows': 3
            })
        }
