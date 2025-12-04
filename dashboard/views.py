from __future__ import annotations

from datetime import date
from calendar import monthrange
from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils import timezone
from django.views import View

from expenses.models import Transaction, Category
from users.models import Profile


class DashboardView(LoginRequiredMixin, View):
    """
    Overview page with charts and summary numbers.
    """

    def get(self, request: HttpRequest) -> HttpResponse:
        today = timezone.now().date()
        first_day = today.replace(day=1)
        last_day = date(today.year, today.month, monthrange(today.year, today.month)[1])

        qs = Transaction.objects.filter(user=request.user)
        month_qs = qs.filter(date__range=(first_day, last_day))

        total_expenses = month_qs.filter(is_income=False).aggregate(
            total=Sum("amount")
        )["total"] or 0
        total_income = month_qs.filter(is_income=True).aggregate(
            total=Sum("amount")
        )["total"] or 0

        # Category-wise breakdown
        category_data = (
            month_qs.filter(is_income=False)
            .values("category__name")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )

        # Monthly trend for last 6 months
        trend_labels: list[str] = []
        trend_income: list[float] = []
        trend_expenses: list[float] = []

        for i in range(5, -1, -1):
            month_date = (today.replace(day=15) - timezone.timedelta(days=30 * i))
            m_first = month_date.replace(day=1)
            m_last = date(
                m_first.year,
                m_first.month,
                monthrange(m_first.year, m_first.month)[1],
            )
            m_qs = qs.filter(date__range=(m_first, m_last))
            trend_labels.append(m_first.strftime("%b %Y"))
            trend_income.append(
                float(
                    m_qs.filter(is_income=True).aggregate(total=Sum("amount"))["total"]
                    or 0
                )
            )
            trend_expenses.append(
                float(
                    m_qs.filter(is_income=False).aggregate(total=Sum("amount"))["total"]
                    or 0
                )
            )

        profile, _ = Profile.objects.get_or_create(user=request.user)
        budget_info = profile.get_budget_progress(float(total_expenses))

        context: dict[str, Any] = {
            "total_expenses": total_expenses,
            "total_income": total_income,
            "net_savings": total_income - total_expenses,
            "category_data": list(category_data),
            "trend_labels": trend_labels,
            "trend_income": trend_income,
            "trend_expenses": trend_expenses,
            "budget_info": budget_info,
        }
        return render(request, "dashboard/home.html", context)


