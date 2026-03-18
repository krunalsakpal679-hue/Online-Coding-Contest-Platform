# problems/forms.py
from django import forms
from .models import Problem, Tag

class ProblemForm(forms.ModelForm):
    class Meta:
        model = Problem
        fields = [
            'title', 'statement', 'input_format', 'output_format',
            'sample_input', 'sample_output', 'editorial', 'difficulty',
            'time_limit', 'memory_limit', 'status', 'tags'
        ]
        widgets = {
            'statement': forms.Textarea(attrs={'rows': 12}),
            'sample_input': forms.Textarea(attrs={'rows': 6, 'style': 'font-family: monospace;'}),
            'sample_output': forms.Textarea(attrs={'rows': 6, 'style': 'font-family: monospace;'}),
            'editorial': forms.Textarea(attrs={'rows': 8}),
            'tags': forms.CheckboxSelectMultiple(),
        }

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 5:
            raise forms.ValidationError("Title must be at least 5 characters long.")
        return title

class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ['name']
