from datetime import time
from django import forms
from django.utils import timezone
from .models import Booking

class BookingForm(forms.ModelForm):
    time = forms.TypedChoiceField(label='Время', choices=[(f'{h}:00', f'{h}:00') for h in range(18, 22)], coerce=time.fromisoformat)

    class Meta:
        model = Booking
        fields = ['date', 'time', 'room']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}

    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.localdate():
            raise forms.ValidationError('Нельзя выбрать прошедшую дату.')
        return date
