from __future__ import annotations

from typing import Any

from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserCreationForm,
    UserChangeForm,
)

from .models import User, Profile


class UserRegistrationForm(UserCreationForm):
    """
    Registration form using email + password.
    """

    email = forms.EmailField(required=True)
    full_name = forms.CharField(required=False, max_length=255)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "username", "full_name")


class UserLoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email")


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("monthly_budget",)


class UserUpdateForm(UserChangeForm):
    password = None  # hide password field

    class Meta:
        model = User
        fields = ("full_name", "email")


