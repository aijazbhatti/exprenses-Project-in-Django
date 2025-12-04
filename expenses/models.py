from __future__ import annotations

from typing import Any

from django.conf import settings
from django.db import models
from django.utils import timezone

User = settings.AUTH_USER_MODEL


class Category(models.Model):
    """
    User-defined category for expenses/income.
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="categories")
    name = models.CharField(max_length=100)
    is_income = models.BooleanField(
        default=False, help_text="If checked, category is for income instead of expenses."
    )

    class Meta:
        unique_together = ("user", "name", "is_income")
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Transaction(models.Model):
    """
    Single table for both income and expenses, distinguished by `is_income`.
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="transactions")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions",
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=255)
    date = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True)
    receipt = models.ImageField(upload_to="receipts/", null=True, blank=True)
    is_income = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self) -> str:  # pragma: no cover - trivial
        kind = "Income" if self.is_income else "Expense"
        return f"{kind} {self.amount} on {self.date}"


