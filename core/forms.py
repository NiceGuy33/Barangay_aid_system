from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import IDRequest, Resident


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=False, help_text="Optional")

    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ("email",)


class ResidentForm(forms.ModelForm):
    class Meta:
        model = Resident
        fields = (
            "first_name",
            "middle_name",
            "last_name",
            "suffix",
            "birthdate",
            "address",
        )


class IDRequestForm(forms.ModelForm):
    class Meta:
        model = IDRequest
        fields = ("purpose",)


class IDRequestReviewForm(forms.ModelForm):
    """Captures reviewer notes during approve/reject/issue workflow."""

    class Meta:
        model = IDRequest
        fields = ("reviewed_notes",)


