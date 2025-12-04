from __future__ import annotations

from typing import Any

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model using email as unique identifier for authentication.
    """

    email = models.EmailField("email address", unique=True)
    full_name = models.CharField(max_length=255, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = ["username"]

    def __str__(self) -> str:
        return self.email or self.username


class Profile(models.Model):
    """
    Additional per-user settings and preferences.
    """

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    monthly_budget = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Optional monthly budget for expenses.",
    )

    def __str__(self) -> str:  # pragma: no cover - trivial
        return f"Profile of {self.user}"

    def get_budget_progress(self, total_expenses: float) -> dict[str, Any]:
        """
        Return helper data for budget progress bar.
        """
        if not self.monthly_budget or self.monthly_budget == 0:
            return {"has_budget": False, "percent": 0}
        percent = min(float(total_expenses) / float(self.monthly_budget) * 100.0, 100.0)
        return {"has_budget": True, "percent": round(percent, 2)}


