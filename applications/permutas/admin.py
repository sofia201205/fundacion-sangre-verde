from django.contrib import admin
from django.conf import settings
from django.core.mail import send_mail
from .models import SolicitudPermuta, DocumentoPermuta, CoincidenciaPermuta
from .views import detectar_y_notificar_coincidencias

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

        obj.full_clean()
        super().save_model(request, obj, form, change)

        if obj.estado == 'aprobada' and estado_anterior != 'aprobada':
            send_mail(
                subject="Tu solicitud de permuta fue aprobada",
                message=f"Hola {obj.solicitante.first_name}, tu solicitud de permuta ({obj.ciudad_origen} -> {obj.ciudad_destino}) ya está publicada en el banco.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[obj.solicitante.email],
                fail_silently=True,
            )
            detectar_y_notificar_coincidencias(obj)

        elif obj.estado == 'rechazada' and estado_anterior != 'rechazada':
            send_mail(
                subject="Tu solicitud de permuta fue rechazada",
                message=f"Hola {obj.solicitante.first_name}, tu solicitud fue rechazada por el siguiente motivo:\n\n{obj.motivo_rechazo.strip()}\n\nPuedes ingresar una nueva solicitud corregida en la plataforma.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[obj.solicitante.email],
                fail_silently=True,
            )


@admin.register(DocumentoPermuta)
class DocumentoPermutaAdmin(admin.ModelAdmin):
    list_display = ('id', 'permuta', 'tipo', 'fecha_subida')


@admin.register(CoincidenciaPermuta)
class CoincidenciaPermutaAdmin(admin.ModelAdmin):
    list_display = ('id', 'permuta_1', 'permuta_2', 'estado', 'fecha')
    list_filter = ('estado',)
