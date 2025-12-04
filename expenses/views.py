from __future__ import annotations

from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.http import HttpRequest, HttpResponse, StreamingHttpResponse
from django.utils import timezone
from django.contrib import messages
from django.shortcuts import redirect

import csv

from .models import Transaction, Category
from .forms import ExpenseForm, IncomeForm, CategoryForm


class TransactionListView(LoginRequiredMixin, ListView):
    model = Transaction
    paginate_by = 20
    template_name = "expenses/transaction_list.html"
    context_object_name = "transactions"

    def get_queryset(self):
        qs = Transaction.objects.filter(user=self.request.user)

        # Filtering
        type_filter = self.request.GET.get("type")
        start_date = self.request.GET.get("start_date")
        end_date = self.request.GET.get("end_date")
        category_id = self.request.GET.get("category")
        search = self.request.GET.get("search")

        if type_filter == "income":
            qs = qs.filter(is_income=True)
        elif type_filter == "expense":
            qs = qs.filter(is_income=False)

        if start_date:
            qs = qs.filter(date__gte=start_date)
        if end_date:
            qs = qs.filter(date__lte=end_date)
        if category_id:
            qs = qs.filter(category_id=category_id)
        if search:
            qs = qs.filter(description__icontains=search)

        return qs

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.filter(user=self.request.user)
        return context


class ExpenseCreateView(LoginRequiredMixin, CreateView):
    model = Transaction
    form_class = ExpenseForm
    template_name = "expenses/expense_form.html"
    success_url = reverse_lazy("expenses:list")

    def get_form_kwargs(self) -> dict[str, Any]:
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.is_income = False
        messages.success(self.request, "Expense added successfully.")
        return super().form_valid(form)


class ExpenseUpdateView(ExpenseCreateView, UpdateView):
    success_url = reverse_lazy("expenses:list")


class IncomeCreateView(LoginRequiredMixin, CreateView):
    model = Transaction
    form_class = IncomeForm
    template_name = "expenses/income_form.html"
    success_url = reverse_lazy("expenses:list")

    def get_form_kwargs(self) -> dict[str, Any]:
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.is_income = True
        messages.success(self.request, "Income added successfully.")
        return super().form_valid(form)


class IncomeUpdateView(IncomeCreateView, UpdateView):
    success_url = reverse_lazy("expenses:list")


class TransactionDeleteView(LoginRequiredMixin, DeleteView):
    model = Transaction
    template_name = "expenses/transaction_confirm_delete.html"
    success_url = reverse_lazy("expenses:list")


class CategoryListView(LoginRequiredMixin, ListView):
    model = Category
    template_name = "expenses/category_list.html"
    context_object_name = "categories"

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)


class CategoryCreateView(LoginRequiredMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = "expenses/category_form.html"
    success_url = reverse_lazy("expenses:categories")

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Category created.")
        return super().form_valid(form)


class CategoryUpdateView(LoginRequiredMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = "expenses/category_form.html"
    success_url = reverse_lazy("expenses:categories")


class CategoryDeleteView(LoginRequiredMixin, DeleteView):
    model = Category
    template_name = "expenses/category_confirm_delete.html"
    success_url = reverse_lazy("expenses:categories")


class ExportCSVView(LoginRequiredMixin, View):
    """
    Export all user's transactions to CSV.
    """

    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        response = StreamingHttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="transactions.csv"'
        writer = csv.writer(response)
        writer.writerow(
            ["Date", "Type", "Category", "Amount", "Description", "Notes"]
        )
        for tx in Transaction.objects.filter(user=request.user).order_by("date"):
            writer.writerow(
                [
                    tx.date.isoformat(),
                    "Income" if tx.is_income else "Expense",
                    tx.category.name if tx.category else "",
                    tx.amount,
                    tx.description,
                    tx.notes,
                ]
            )
        return response


