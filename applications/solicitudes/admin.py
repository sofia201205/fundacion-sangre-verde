from django.contrib import admin

from .models import (
    AccesoSolicitudes,
    DocumentoSolicitud,
    Solicitud,
)


class DocumentoSolicitudInline(admin.TabularInline):
    model = DocumentoSolicitud
    extra = 1


@admin.register(Solicitud)
class SolicitudAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "beneficiario",
        "area",
        "estado",
        "fecha_solicitud",
    )
    list_filter = ("area", "estado")
    search_fields = ("beneficiario", "motivo")
    inlines = [DocumentoSolicitudInline]


@admin.register(AccesoSolicitudes)
class AccesoSolicitudesAdmin(admin.ModelAdmin):
    list_display = ("usuario", "area", "todas_las_areas")
    list_filter = ("area", "todas_las_areas")

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser