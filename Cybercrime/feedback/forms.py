from django import forms
from .models import Feedback

class FeedbackForm(forms.ModelForm):
    rating = forms.ChoiceField(
        choices=[(i, str(i)) for i in range(1, 6)],
        widget=forms.RadioSelect(attrs={'class': 'star-rating-input'}),
        label="Rate the complaint handling process (1-5 stars)"
    )

    class Meta:
        model = Feedback
        fields = ['rating', 'comments']
        widgets = {
            'comments': forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'Write your suggestions or comments here...', 'rows': 4}),
        }
