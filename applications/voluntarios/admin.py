
from django.contrib import admin
from .models import (
    PostulacionVoluntario,
    DocumentoPostulacion,
    EvaluacionPostulacion,
    InvitacionCuentaVoluntario,
    Profesional,
)


@admin.register(PostulacionVoluntario)
class PostulacionVoluntarioAdmin(admin.ModelAdmin):
    list_display = (
        "id_postulacion",
        "nombres",
        "apellidos",
        "rut",
        "correo",
        "area_interes",
        "estado",
        "fecha_postulacion",
    )
    list_filter = ("estado", "area_interes")
    search_fields = ("nombres", "apellidos", "rut", "correo")


@admin.register(DocumentoPostulacion)
class DocumentoPostulacionAdmin(admin.ModelAdmin):
    list_display = (
        "id_documento_postulacion",
        "postulacion",
        "tipo_documento",
        "fecha_adjunto",
    )
    list_filter = ("tipo_documento",)


@admin.register(EvaluacionPostulacion)
class EvaluacionPostulacionAdmin(admin.ModelAdmin):
    list_display = (
        "id_evaluacion",
        "postulacion",
        "evaluador",
        "resultado",
        "fecha_evaluacion",
    )
    list_filter = ("resultado",)


@admin.register(InvitacionCuentaVoluntario)
class InvitacionCuentaVoluntarioAdmin(admin.ModelAdmin):
    list_display = (
        "postulacion",
        "fecha_creacion",
        "fecha_vencimiento",
        "fecha_uso",
    )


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
