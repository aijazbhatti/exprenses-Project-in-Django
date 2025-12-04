from __future__ import annotations

from datetime import date
from calendar import monthrange
from typing import Any

from django.db.models import Sum
from django.utils import timezone
from rest_framework import generics, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from expenses.models import Transaction, Category
from users.models import Profile

from .serializers import (
    RegisterSerializer,
    UserSerializer,
    CategorySerializer,
    TransactionSerializer,
)


class RegisterApiView(generics.CreateAPIView):
    """
    POST /api/auth/register/
    """

    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeApiView(generics.RetrieveAPIView):
    """
    GET /api/auth/me/
    """

    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class CategoryViewSet(viewsets.ModelViewSet):
    """
    /api/categories/
    """

    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer: CategorySerializer) -> None:
        serializer.save(user=self.request.user)


class TransactionViewSet(viewsets.ModelViewSet):
    """
    /api/transactions/
    """

    serializer_class = TransactionSerializer

    def get_queryset(self):
        qs = Transaction.objects.filter(user=self.request.user)
        tx_type = self.request.query_params.get("type")
        if tx_type == "income":
            qs = qs.filter(is_income=True)
        elif tx_type == "expense":
            qs = qs.filter(is_income=False)
        return qs

    def perform_create(self, serializer: TransactionSerializer) -> None:
        serializer.save(user=self.request.user)


class DashboardSummaryApiView(APIView):
    """
    GET /api/dashboard/summary/
    """

    def get(self, request, *args: Any, **kwargs: Any) -> Response:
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

        profile, _ = Profile.objects.get_or_create(user=request.user)

        data = {
            "total_income": float(total_income),
            "total_expenses": float(total_expenses),
            "net_savings": float(total_income - total_expenses),
            "monthly_budget": float(profile.monthly_budget or 0),
        }
        return Response(data)


