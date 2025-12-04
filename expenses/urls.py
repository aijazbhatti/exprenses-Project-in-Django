from __future__ import annotations

from django.urls import path

from .views import (
    TransactionListView,
    ExpenseCreateView,
    ExpenseUpdateView,
    IncomeCreateView,
    IncomeUpdateView,
    TransactionDeleteView,
    CategoryListView,
    CategoryCreateView,
    CategoryUpdateView,
    CategoryDeleteView,
    ExportCSVView,
)

app_name = "expenses"

urlpatterns = [
    path("", TransactionListView.as_view(), name="list"),
    path("expenses/add/", ExpenseCreateView.as_view(), name="expense_add"),
    path("expenses/<int:pk>/edit/", ExpenseUpdateView.as_view(), name="expense_edit"),
    path("income/add/", IncomeCreateView.as_view(), name="income_add"),
    path("income/<int:pk>/edit/", IncomeUpdateView.as_view(), name="income_edit"),
    path("transactions/<int:pk>/delete/", TransactionDeleteView.as_view(), name="transaction_delete"),
    path("categories/", CategoryListView.as_view(), name="categories"),
    path("categories/add/", CategoryCreateView.as_view(), name="category_add"),
    path("categories/<int:pk>/edit/", CategoryUpdateView.as_view(), name="category_edit"),
    path("categories/<int:pk>/delete/", CategoryDeleteView.as_view(), name="category_delete"),
    path("export/csv/", ExportCSVView.as_view(), name="export_csv"),
]


