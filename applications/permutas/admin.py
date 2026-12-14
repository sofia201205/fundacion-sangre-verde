from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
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
        estado_anterior = None
        if change and obj.pk:
            estado_anterior = SolicitudPermuta.objects.filter(pk=obj.pk).values_list('estado', flat=True).first()

        # Si el administrador está cambiando el estado de la solicitud, exigir el permiso específico
        if change and estado_anterior != obj.estado:
            if not request.user.has_perm('permutas.revisar_permuta'):
                raise PermissionDenied("No tienes permiso para aprobar o rechazar solicitudes de permuta.")

            if obj.estado == 'aprobada':
                # Dejamos el estado anterior para que aprobar_solicitud_permuta haga el cambio atómico y envíe correos
                obj.estado = estado_anterior
                obj.full_clean()
                super().save_model(request, obj, form, change)
                procesada, _ = aprobar_solicitud_permuta(obj.pk)
                if not procesada:
                    messages.warning(request, "La solicitud ya no estaba pendiente y no pudo ser aprobada.")
                return

            elif obj.estado == 'rechazada':
                motivo = (obj.motivo_rechazo or '').strip()
                if not motivo:
                    messages.error(request, "Debes indicar un motivo obligatorio para rechazar la solicitud.")
                    return
                obj.estado = estado_anterior
                obj.full_clean()
                super().save_model(request, obj, form, change)
                procesada, _ = rechazar_solicitud_permuta(obj.pk, motivo)
                if not procesada:
                    messages.warning(request, "La solicitud ya no estaba pendiente y no pudo ser rechazada.")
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
