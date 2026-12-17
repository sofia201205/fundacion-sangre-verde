from django.db import models
from django.conf import settings
from pathlib import Path
from .validators import validar_credencial_ticar
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage

EXTENSIONES_TICAR_PERMITIDAS = {'.pdf', '.jpg', '.jpeg', '.png'}
TAMANO_MAX_TICAR = 5 * 1024 * 1024  # 5 MB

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

def validar_archivo_ticar(archivo):
    if not archivo:
        raise ValidationError("La credencial TICAR es obligatoria.")

    ext = Path(archivo.name).suffix.lower()
    if ext not in EXTENSIONES_TICAR_PERMITIDAS:
        raise ValidationError("Formato no permitido para TICAR. Usa PDF, JPG o PNG.")

    if archivo.size > TAMANO_MAX_TICAR:
        raise ValidationError("La credencial TICAR no puede superar los 5 MB.")

    pos = archivo.tell() if hasattr(archivo, 'tell') else None
    cabecera = archivo.read(8)
    if pos is not None:
        archivo.seek(pos)

    es_pdf = cabecera.startswith(b'%PDF-')
    es_jpg = cabecera.startswith(b'\xff\xd8\xff')
    es_png = cabecera.startswith(b'\x89PNG\r\n\x1a\n')
    if not (es_pdf or es_jpg or es_png):
        raise ValidationError("El contenido del archivo TICAR no coincide con un PDF, JPG o PNG válido.")

class DocumentoPermuta(models.Model):
    permuta = models.ForeignKey(SolicitudPermuta, on_delete=models.CASCADE, related_name='documentos')
    tipo = models.CharField(max_length=50, default='TICAR')
    archivo = models.FileField(
        upload_to='permutas/credenciales_privadas/',
        storage=private_storage,
        validators=[validar_credencial_ticar],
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


