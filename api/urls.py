from __future__ import annotations

from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import (
    RegisterApiView,
    MeApiView,
    CategoryViewSet,
    TransactionViewSet,
    DashboardSummaryApiView,
)

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("transactions", TransactionViewSet, basename="transaction")

urlpatterns = [
    # Auth
    path("auth/register/", RegisterApiView.as_view(), name="auth-register"),
    path("auth/me/", MeApiView.as_view(), name="auth-me"),
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Data
    path("dashboard/summary/", DashboardSummaryApiView.as_view(), name="dashboard-summary"),
    path("", include(router.urls)),
]


