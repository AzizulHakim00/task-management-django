from django import forms

from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "description", "priority", "status", "due_date"]
        widgets = {
            "title": forms.TextInput(
                attrs={"placeholder": "e.g. Prepare the project presentation", "autofocus": True}
            ),
            "description": forms.Textarea(
                attrs={
                    "placeholder": "Add notes, requirements, or useful context…",
                    "rows": 5,
                }
            ),
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if len(title) < 3:
            raise forms.ValidationError("Please enter at least 3 characters.")
        return title
