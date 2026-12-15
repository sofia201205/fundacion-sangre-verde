from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from .models import SolicitudPermuta, DocumentoPermuta, CoincidenciaPermuta
from .views import aprobar_solicitud_permuta, rechazar_solicitud_permuta


class DocumentoPermutaInline(admin.TabularInline):
    model = DocumentoPermuta
    extra = 0
    readonly_fields = ('tipo', 'archivo', 'fecha_subida')


@admin.register(SolicitudPermuta)
class SolicitudPermutaAdmin(admin.ModelAdmin):
    list_display = ('id', 'solicitante', 'ciudad_origen', 'ciudad_destino', 'grado', 'estado', 'fecha_creacion')
    list_filter = ('estado', 'ciudad_origen', 'ciudad_destino')
    search_fields = ('solicitante__email', 'solicitante__first_name', 'solicitante__last_name', 'ciudad_origen', 'ciudad_destino')
    inlines = [DocumentoPermutaInline]

    def save_model(self, request, obj, form, change):
        if not change or not obj.pk:
            obj.full_clean()
            super().save_model(request, obj, form, change)
            return

        with transaction.atomic():
            actual = SolicitudPermuta.objects.select_for_update().get(pk=obj.pk)
            estado_anterior = actual.estado

            if estado_anterior != obj.estado:
                if not request.user.has_perm('permutas.revisar_permuta'):
                    raise PermissionDenied("No tienes permiso para aprobar o rechazar solicitudes de permuta.")

                if obj.estado == 'aprobada':
                    procesada, _, correo_ok = aprobar_solicitud_permuta(
                        obj.pk,
                        campos_extra={
                            'ciudad_origen': obj.ciudad_origen,
                            'ciudad_destino': obj.ciudad_destino,
                            'grado': obj.grado,
                        },
                    )
                    if not procesada:
                        messages.warning(request, "La solicitud ya no estaba pendiente y no pudo ser aprobada.")
                    elif not correo_ok:
                        messages.warning(request, "La solicitud fue aprobada, pero falló el envío del correo de notificación.")
                    return

                elif obj.estado == 'rechazada':
                    motivo = (obj.motivo_rechazo or '').strip()
                    if not motivo:
                        messages.error(request, "Debes indicar un motivo obligatorio para rechazar la solicitud.")
                        return
                    procesada, _, correo_ok = rechazar_solicitud_permuta(
                        obj.pk,
                        motivo,
                        campos_extra={
                            'ciudad_origen': obj.ciudad_origen,
                            'ciudad_destino': obj.ciudad_destino,
                            'grado': obj.grado,
                        },
                    )
                    if not procesada:
                        messages.warning(request, "La solicitud ya no estaba pendiente y no pudo ser rechazada.")
                    elif not correo_ok:
                        messages.warning(request, "La solicitud fue rechazada, pero falló el envío del correo de notificación.")
                    return

            obj.full_clean()
            super().save_model(request, obj, form, change)


@admin.register(DocumentoPermuta)
class DocumentoPermutaAdmin(admin.ModelAdmin):
    list_display = ('id', 'permuta', 'tipo', 'fecha_subida')


@admin.register(CoincidenciaPermuta)
class CoincidenciaPermutaAdmin(admin.ModelAdmin):
    list_display = ('id', 'permuta_1', 'permuta_2', 'estado', 'fecha')
    list_filter = ('estado',)

