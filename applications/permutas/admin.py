from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from .models import SolicitudPermuta, DocumentoPermuta, CoincidenciaPermuta
from .views import _enviar_correo_seguro, aprobar_solicitud_permuta, detectar_y_notificar_coincidencias, rechazar_solicitud_permuta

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
        # 1. Creación nueva desde Django Admin
        if not change or not obj.pk:
            if obj.estado != 'pendiente':
                if not request.user.has_perm('permutas.revisar_permuta'):
                    raise PermissionDenied("No tienes permiso para crear solicitudes directamente aprobadas o rechazadas.")
                if obj.estado == 'rechazada' and not (obj.motivo_rechazo or '').strip():
                    raise ValidationError("Debes indicar un motivo obligatorio para rechazar la solicitud.")

            with transaction.atomic():
                obj.full_clean()
                super().save_model(request, obj, form, change)

                if obj.estado == 'aprobada':
                    def _notificar_creacion_aprobada():
                        ok = _enviar_correo_seguro(
                            subject="Tu solicitud de permuta fue aprobada",
                            message=f"Hola {obj.solicitante.first_name}, tu solicitud de permuta ({obj.ciudad_origen} -> {obj.ciudad_destino}) ya está publicada en el banco.",
                            recipient_list=[obj.solicitante.email],
                        )
                        if not ok:
                            messages.warning(request, "La solicitud fue aprobada, pero falló el envío del correo de notificación.")
                        detectar_y_notificar_coincidencias(obj)

                    transaction.on_commit(_notificar_creacion_aprobada)
            return

        # 2. Edición de una solicitud existente desde Django Admin
        with transaction.atomic():
            actual = SolicitudPermuta.objects.select_for_update().get(pk=obj.pk)
            estado_anterior = actual.estado

            if estado_anterior != obj.estado:
                if not request.user.has_perm('permutas.revisar_permuta'):
                    raise PermissionDenied("No tienes permiso para aprobar, rechazar o cambiar el estado de solicitudes.")

                if estado_anterior in ('aprobada', 'rechazada') and obj.estado == 'pendiente':
                    messages.error(request, "No se puede devolver a 'pendiente' una solicitud que ya fue procesada.")
                    return

                if obj.estado == 'aprobada':
                    procesada, permuta_act, _ = aprobar_solicitud_permuta(
                        obj.pk,
                        campos_extra={
                            'ciudad_origen': obj.ciudad_origen,
                            'ciudad_destino': obj.ciudad_destino,
                            'grado': obj.grado,
                        },
                        notificar=False,
                    )
                    if not procesada:
                        messages.warning(request, "La solicitud ya no estaba pendiente y no pudo ser aprobada.")
                    else:
                        def _on_commit_aprobacion_admin():
                            ok = _enviar_correo_seguro(
                                subject="Tu solicitud de permuta fue aprobada",
                                message=f"Hola {permuta_act.solicitante.first_name}, tu solicitud de permuta ({permuta_act.ciudad_origen} -> {permuta_act.ciudad_destino}) ya está publicada en el banco.",
                                recipient_list=[permuta_act.solicitante.email],
                            )
                            if not ok:
                                messages.warning(request, "La solicitud fue aprobada, pero falló el envío del correo de notificación.")
                            detectar_y_notificar_coincidencias(permuta_act)

                        transaction.on_commit(_on_commit_aprobacion_admin)
                    return

                elif obj.estado == 'rechazada':
                    motivo = (obj.motivo_rechazo or '').strip()
                    if not motivo:
                        messages.error(request, "Debes indicar un motivo obligatorio para rechazar la solicitud.")
                        return
                    procesada, permuta_act, _ = rechazar_solicitud_permuta(
                        obj.pk,
                        motivo,
                        campos_extra={
                            'ciudad_origen': obj.ciudad_origen,
                            'ciudad_destino': obj.ciudad_destino,
                            'grado': obj.grado,
                        },
                        notificar=False,
                    )
                    if not procesada:
                        messages.warning(request, "La solicitud ya no estaba pendiente y no pudo ser rechazada.")
                    else:
                        def _on_commit_rechazo_admin():
                            ok = _enviar_correo_seguro(
                                subject="Tu solicitud de permuta fue rechazada",
                                message=f"Hola {permuta_act.solicitante.first_name}, tu solicitud fue rechazada por el siguiente motivo:\n\n{motivo}\n\nPuedes ingresar una nueva solicitud corrigiendo los antecedentes.",
                                recipient_list=[permuta_act.solicitante.email],
                            )
                            if not ok:
                                messages.warning(request, "La solicitud fue rechazada, pero falló el envío del correo de notificación.")

                        transaction.on_commit(_on_commit_rechazo_admin)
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

