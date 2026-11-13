from django.contrib import admin

from .models import Profesional


@admin.register(Profesional)
class ProfesionalAdmin(admin.ModelAdmin):
    list_display = ("usuario", "area", "activo")
    list_filter = ("area", "activo")
    search_fields = (
        "usuario__nombres",
        "usuario__apellidos",
        "usuario__rut",
    )
    list_select_related = ("usuario", "area")

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser