from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage

private_storage = FileSystemStorage(
    location=getattr(settings, 'PRIVATE_MEDIA_ROOT', settings.BASE_DIR / 'documentos_privados')
)

class SolicitudPermuta(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente de revisión'),
        ('aprobada', 'Aprobada'),
        ('rechazada', 'Rechazada'),
    ]
    solicitante = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='permutas')
    ciudad_origen = models.CharField(max_length=100)
    ciudad_destino = models.CharField(max_length=100)
    grado = models.CharField(max_length=80)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    motivo_rechazo = models.TextField(blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()
        if self.estado == 'rechazada' and not (self.motivo_rechazo and self.motivo_rechazo.strip()):
            raise ValidationError({
                'motivo_rechazo': 'Debes indicar un motivo obligatorio cuando la solicitud es rechazada.'
            })

    def __str__(self):
        return f"{self.solicitante} ({self.ciudad_origen} -> {self.ciudad_destino})"

    class Meta:
        permissions = [
            ("revisar_permuta", "Puede aprobar o rechazar solicitudes de permuta"),
        ]

class DocumentoPermuta(models.Model):
    permuta = models.ForeignKey(SolicitudPermuta, on_delete=models.CASCADE, related_name='documentos')
    tipo = models.CharField(max_length=50, default='TICAR')
    archivo = models.FileField(
        upload_to='permutas/credenciales_privadas/',
        storage=private_storage,
    )
    fecha_subida = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.tipo} - Solicitud #{self.permuta.id}"

class CoincidenciaPermuta(models.Model):
    permuta_1 = models.ForeignKey(SolicitudPermuta, on_delete=models.CASCADE, related_name='coincidencias_como_1')
    permuta_2 = models.ForeignKey(SolicitudPermuta, on_delete=models.CASCADE, related_name='coincidencias_como_2')
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=30, default='Notificada')

    class Meta:
        unique_together = ('permuta_1', 'permuta_2')


