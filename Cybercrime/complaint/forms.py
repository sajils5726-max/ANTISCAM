from django import forms
from .models import Complaint

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={'class': 'form-input', 'multiple': True}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result

class ComplaintForm(forms.ModelForm):
    incident_date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'class': 'form-input', 'type': 'datetime-local'}),
        help_text="Date and time when the crime took place."
    )
    evidence_files = MultipleFileField(label="Evidence Files", required=False, help_text="Upload one or multiple support documents/images/videos.")

    class Meta:
        model = Complaint
        fields = ['crime_type', 'title', 'description', 'incident_date', 'incident_location', 'financial_loss']
        widgets = {
            'crime_type': forms.Select(attrs={'class': 'form-input'}),
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Brief title of the crime'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'Detailed explanation of the cyber crime incident (how it happened, who was involved, any financial loss, etc.)', 'rows': 6}),
            'incident_location': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Platform or physical location (e.g. Facebook, online banking website, City Name)'}),
            'financial_loss': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Financial Loss in INR (if applicable)', 'step': '0.01'}),
        }
