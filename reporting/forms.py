from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Report, User 

# --- CustomUserCreationForm ---
class CustomUserCreationForm(UserCreationForm):
    phone_number = forms.CharField(max_length=15, label="Phone Number (e.g., +919876543210)")

    class Meta(UserCreationForm.Meta):
        fields = ('username', 'phone_number',)

    def save(self, commit=True):
        user = super(CustomUserCreationForm, self).save(commit=False)
        if commit:
            user.save()
            phone = self.cleaned_data.get('phone_number')
            user.profile.phone_number = phone
            user.profile.save()
        return user

# --- ReportForm ---
class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['title', 'description', 'location_text', 'photo_before', 'latitude', 'longitude']
        
        widgets = {
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
        }

# --- NEW: FEEDBACK FORM ---
class FeedbackForm(forms.ModelForm):
    # Create user-friendly choices for the rating
    RATING_CHOICES = (
        (5, '★★★★★ (Excellent)'),
        (4, '★★★★☆ (Good)'),
        (3, '★★★☆☆ (Okay)'),
        (2, '★★☆☆☆ (Poor)'),
        (1, '★☆☆☆☆ (Terrible)'),
    )

    feedback_rating = forms.ChoiceField(
        choices=RATING_CHOICES,
        label="Your Rating",
        widget=forms.Select() # This creates a dropdown menu
    )
    
    feedback_comment = forms.CharField(
        label="Your Comments (Optional)",
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell us about your experience...'}),
        required=False # Make the comment optional
    )

    class Meta:
        model = Report
        # This form will only update these two fields
        fields = ['feedback_rating', 'feedback_comment']