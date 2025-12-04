from __future__ import annotations

from typing import Any

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View

from .forms import UserRegistrationForm, ProfileForm, UserUpdateForm, UserLoginForm
from .models import Profile, User


class UserLoginView(LoginView):
    template_name = "users/login.html"
    authentication_form = UserLoginForm


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("users:login")


class RegisterView(View):
    """
    Simple email + password registration view.
    """

    def get(self, request: HttpRequest) -> HttpResponse:
        form = UserRegistrationForm()
        return render(request, "users/register.html", {"form": form})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user: User = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, "Welcome! Your account has been created.")
            return redirect("dashboard:home")
        return render(request, "users/register.html", {"form": form})


class UserPasswordResetView(PasswordResetView):
    template_name = "users/password_reset.html"
    email_template_name = "users/password_reset_email.html"
    success_url = reverse_lazy("users:password_reset_done")


class UserPasswordResetDoneView(PasswordResetDoneView):
    template_name = "users/password_reset_done.html"


class UserPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "users/password_reset_confirm.html"
    success_url = reverse_lazy("users:password_reset_complete")


class UserPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "users/password_reset_complete.html"


class ProfileView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest) -> HttpResponse:
        profile, _ = Profile.objects.get_or_create(user=request.user)
        profile_form = ProfileForm(instance=profile)
        user_form = UserUpdateForm(instance=request.user)
        return render(
            request,
            "users/profile.html",
            {"profile_form": profile_form, "user_form": user_form},
        )

    def post(self, request: HttpRequest) -> HttpResponse:
        profile, _ = Profile.objects.get_or_create(user=request.user)
        profile_form = ProfileForm(request.POST, instance=profile)
        user_form = UserUpdateForm(request.POST, instance=request.user)
        if profile_form.is_valid() and user_form.is_valid():
            profile_form.save()
            user_form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("users:profile")
        return render(
            request,
            "users/profile.html",
            {"profile_form": profile_form, "user_form": user_form},
        )


@login_required
def toggle_dark_mode(request: HttpRequest) -> HttpResponse:
    """
    Toggle dark mode flag stored in session.
    """

    current = request.session.get("dark_mode", False)
    request.session["dark_mode"] = not current
    return redirect(request.META.get("HTTP_REFERER", "dashboard:home"))


