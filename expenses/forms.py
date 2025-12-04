from __future__ import annotations

from django import forms

from .models import Transaction, Category


class DateInput(forms.DateInput):
    input_type = "date"


class BaseTransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ("amount", "description", "category", "date", "notes", "receipt")
        widgets = {
            "date": DateInput(),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["category"].queryset = Category.objects.filter(
                user=user, is_income=self.is_income_form
            )


class ExpenseForm(BaseTransactionForm):
    is_income_form = False


class IncomeForm(BaseTransactionForm):
    is_income_form = True


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "is_income")


