from django.contrib import admin
from django.urls import include, path

from .health import health

urlpatterns = [
    path("health", health),
    path("health/", health),
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("catalog.urls")),
    path("api/streaming/", include("streaming.urls")),
    path("api/", include("library.urls")),
]
