from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("usuarios/", include("applications.usuarios.urls")),
    path("solicitudes/", include("applications.solicitudes.urls")),
]