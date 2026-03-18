# contests/forms.py
from django import forms
from django.forms import inlineformset_factory
from django.utils import timezone
from .models import Contest, ContestProblem

class ContestForm(forms.ModelForm):
    class Meta:
        model = Contest
        fields = ['title', 'description', 'start_time', 'end_time', 'is_public', 'is_rated']
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if start_time and end_time:
            if end_time <= start_time:
                raise forms.ValidationError({'end_time': "End time must be after start time."})
            
            duration = (end_time - start_time).total_seconds() / 60
            if duration < 30:
                raise forms.ValidationError("Contest duration must be at least 30 minutes.")
            
            if not self.instance.pk and start_time < timezone.now():
                raise forms.ValidationError({'start_time': "Start time must be in the future for new contests."})
                
        return cleaned_data

ContestProblemFormSet = inlineformset_factory(
    Contest,
    ContestProblem,
    fields=['problem', 'order', 'points'],
    extra=5,
    can_delete=True,
    widgets={
        'problem': forms.Select(attrs={'class': 'form-select'}),
        'order': forms.NumberInput(attrs={'class': 'form-control'}),
        'points': forms.NumberInput(attrs={'class': 'form-control'}),
    }
)
