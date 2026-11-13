from django.contrib import admin

from .models import DocumentoSolicitud, Solicitud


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