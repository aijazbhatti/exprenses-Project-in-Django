from __future__ import annotations

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include(("users.urls", "users"), namespace="users")),
    path("expenses/", include(("expenses.urls", "expenses"), namespace="expenses")),
    path("", include(("dashboard.urls", "dashboard"), namespace="dashboard")),
    path("api/", include(("api.urls", "api"), namespace="api")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


