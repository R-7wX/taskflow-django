from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Task


class RegisterForm(UserCreationForm):
    """Registration form with email and clean CSS styling."""

    email = forms.EmailField(required=True, help_text="Required. Used for account identification.")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-input")


class TaskForm(forms.ModelForm):
    """Form for creating and updating tasks."""

    class Meta:
        model = Task
        fields = ("title", "description", "priority", "due_date", "is_completed")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-input", "placeholder": "e.g., Finish Django project"}),
            "description": forms.Textarea(
                attrs={"class": "form-input", "rows": 3, "placeholder": "Optional notes or details..."}
            ),
            "priority": forms.Select(attrs={"class": "form-input"}),
            "due_date": forms.DateInput(attrs={"class": "form-input", "type": "date"}),
            "is_completed": forms.CheckboxInput(attrs={"class": "form-checkbox"}),
        }
