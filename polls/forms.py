from django import forms
from django.utils import timezone
from .models import Category, Comment, Poll, Report


class PollCreateForm(forms.Form):
    title = forms.CharField(max_length=180, widget=forms.TextInput(attrs={"placeholder": "Ask a clear question"}))
    description = forms.CharField(
        required=False, max_length=2000,
        widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Add context so people understand the question."})
    )
    category = forms.ModelChoiceField(queryset=Category.objects.all())
    voting_type = forms.ChoiceField(choices=Poll.VotingType.choices)
    visibility = forms.ChoiceField(choices=Poll.Visibility.choices)
    options = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 5, "placeholder": "One answer option per line"}),
        help_text="Enter at least two options, one per line."
    )
    ends_at = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"})
    )
    allow_comments = forms.BooleanField(required=False, initial=True)

    def clean_options(self):
        raw = self.cleaned_data["options"]
        options = [line.strip() for line in raw.splitlines() if line.strip()]
        if len(options) < 2:
            raise forms.ValidationError("Add at least two different options.")
        if len(options) > 12:
            raise forms.ValidationError("A poll can have at most 12 options.")
        if len({item.casefold() for item in options}) != len(options):
            raise forms.ValidationError("Please remove duplicate options.")
        if any(len(item) > 180 for item in options):
            raise forms.ValidationError("Each option must be 180 characters or fewer.")
        return options

    def clean_ends_at(self):
        value = self.cleaned_data.get("ends_at")
        if value and value <= timezone.localtime():
            raise forms.ValidationError("The closing date must be in the future.")
        return value


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(attrs={
                "rows": 3, "maxlength": 1000,
                "placeholder": "Add a thoughtful comment..."
            })
        }


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ["reason", "details"]
        widgets = {"details": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional details"})}
