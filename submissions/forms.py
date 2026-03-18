# submissions/forms.py
from django import forms
from .models import Submission

class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['language', 'code']
        widgets = {
            'code': forms.Textarea(attrs={
                'id': 'code-editor',
                'rows': 20,
                'class': 'code-textarea form-control font-monospace',
                'spellcheck': 'false',
                'autocomplete': 'off',
                'autocorrect': 'off'
            }),
            'language': forms.Select(attrs={'class': 'language-select form-select'}),
        }

    def clean_code(self):
        code = self.cleaned_data.get('code', '').strip()
        if len(code) < 5:
            raise forms.ValidationError("Code must be at least 5 characters long.")
        if len(code) > 65536:
            raise forms.ValidationError("Code exceeds the 64KB maximum limit.")
        return code

    def clean(self):
        cleaned_data = super().clean()
        language = cleaned_data.get('language')
        code = cleaned_data.get('code', '')
        
        if language == 'cpp' and 'system(' in code:
            raise forms.ValidationError("The use of 'system()' is strictly prohibited in C++ submissions.")
            
        return cleaned_data
