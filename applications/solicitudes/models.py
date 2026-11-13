from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models


class Solicitud(models.Model):
    class Estado(models.TextChoices):
        RECIBIDA = "recibida", "Recibida"
        REVISADA = "revisada", "Revisada"
        APROBADA = "aprobada", "Aprobada"
        RECHAZADA = "rechazada", "Rechazada"

    solicitante = models.ForeignKey(
        "usuarios.Usuario",
        on_delete=models.PROTECT,
        related_name="solicitudes",
    )
    area = models.ForeignKey(
        "usuarios.AreaAtencion",
        on_delete=models.PROTECT,
        related_name="solicitudes",
    )
    beneficiario = models.CharField(max_length=200)
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    motivo = models.TextField()
    antecedentes = models.TextField(blank=True)
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.RECIBIDA,
    )

    class Meta:
        ordering = ["-fecha_solicitud"]

    def __str__(self):
        return f"Solicitud {self.pk} - {self.beneficiario}"


def almacenamiento_documentos():
    return FileSystemStorage(
        location=settings.BASE_DIR / "documentos_privados"
    )


class DocumentoSolicitud(models.Model):
    solicitud = models.ForeignKey(
        Solicitud,
        on_delete=models.CASCADE,
        related_name="documentos",
    )
    nombre = models.CharField(max_length=200)
    archivo = models.FileField(
        storage=almacenamiento_documentos,
        upload_to="solicitudes/%Y/%m/",
        max_length=255,
    )
    fecha_subida = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


class AccesoSolicitudes(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="acceso_solicitudes",
    )
    area = models.ForeignKey(
        "usuarios.AreaAtencion",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    todas_las_areas = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Acceso a solicitudes"
        verbose_name_plural = "Accesos a solicitudes"

    def __str__(self):
        return str(self.usuario)


class RevisionSolicitud(models.Model):
    class Resultado(models.TextChoices):
        APROBADA = "aprobada", "Aprobada"
        RECHAZADA = "rechazada", "Rechazada"

    solicitud = models.OneToOneField(
        Solicitud,
        on_delete=models.CASCADE,
        related_name="revision",
    )
    resultado = models.CharField(
        max_length=10,
        choices=Resultado.choices,
    )
    observaciones = models.TextField(blank=True)
    revisado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="revisiones_solicitudes",
    )
    fecha_revision = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return (
            f"Solicitud {self.solicitud_id}: "
            f"{self.get_resultado_display()}"
        )


class NotificacionSolicitud(models.Model):
    solicitud = models.ForeignKey(
        Solicitud,
        on_delete=models.CASCADE,
        related_name="notificaciones",
    )
    destinatario = models.ForeignKey(
        "usuarios.Usuario",
        on_delete=models.PROTECT,
        related_name="notificaciones",
    )
    estado = models.CharField(
        max_length=20,
        choices=Solicitud.Estado.choices,
    )
    mensaje = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    leida = models.BooleanField(default=False)

    class Meta:
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return f"Notificación de solicitud {self.solicitud_id}"
class AsignacionSolicitud(models.Model):
    solicitud = models.OneToOneField(
        Solicitud,
        on_delete=models.CASCADE,
        related_name="asignacion",
    )
    profesional = models.ForeignKey(
        "voluntarios.Profesional",
        on_delete=models.PROTECT,
        related_name="asignaciones",
    )
    asignado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="asignaciones_realizadas",
    )
    fecha_asignacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return (
            f"Solicitud {self.solicitud_id} "
            f"asignada a {self.profesional}"
        )