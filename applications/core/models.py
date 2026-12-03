from django.db import models

class InformacionInstitucional(models.Model):
    historia = models.TextField()
    mision = models.TextField()
    vision = models.TextField()
    valores = models.TextField()
    organigrama = models.TextField()
    areas_trabajo = models.TextField()

    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "Información institucional"
class Publicacion(models.Model):
    ESTADOS = [
        ("borrador", "Borrador"),
        ("programada", "Programada"),
        ("publicada", "Publicada"),
        ("archivada", "Archivada"),
    ]

    ESTADOS_REVISION = [
        ("pendiente", "Pendiente de revisión"),
        ("aprobada", "Aprobada"),
        ("rechazada", "Rechazada"),
    ]

    titulo = models.CharField(max_length=200)
    contenido = models.TextField()
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default="borrador",
    )

    estado_revision = models.CharField(
        max_length=20,
        choices=ESTADOS_REVISION,
        default="pendiente",
    )

    fecha_revision = models.DateTimeField(
        null=True,
        blank=True,
    )
    fecha_publicacion = models.DateTimeField(
        null=True,
        blank=True,
    )
    creada_en = models.DateTimeField(auto_now_add=True)
    actualizada_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.titulo