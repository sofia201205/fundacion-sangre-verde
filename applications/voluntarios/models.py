
from django.conf import settings
from django.db import models


class PostulacionVoluntario(models.Model):

    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        APROBADA = "aprobada", "Aprobada"
        RECHAZADA = "rechazada", "Rechazada"

    id_postulacion = models.AutoField(primary_key=True)

    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    rut = models.CharField(max_length=12)
    correo = models.EmailField()
    telefono = models.CharField(max_length=20)

    area_interes = models.ForeignKey(
        "usuarios.AreaAtencion",
        on_delete=models.PROTECT,
        related_name="postulaciones_voluntariado"
    )

    antecedentes_generales = models.TextField()
    motivacion = models.TextField()

    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.PENDIENTE
    )

    fecha_postulacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["rut"],
                condition=models.Q(
                    estado__in=["pendiente", "aprobada"]
                ),
                name="uniq_vol_post_activa_rut",
            ),
            models.UniqueConstraint(
                fields=["correo"],
                condition=models.Q(
                    estado__in=["pendiente", "aprobada"]
                ),
                name="uniq_vol_post_activa_correo",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.rut:
            self.rut = (
                self.rut.replace(".", "")
                .replace(" ", "")
                .upper()
            )

        if self.correo:
            self.correo = self.correo.strip().lower()

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombres} {self.apellidos} - {self.estado}"


class DocumentoPostulacion(models.Model):

    class TipoDocumento(models.TextChoices):
        ANTECEDENTES = "antecedentes", "Certificado de antecedentes"
        TITULO = "titulo", "Certificado de título profesional"
        CV = "cv", "Currículum vitae"

    id_documento_postulacion = models.AutoField(primary_key=True)

    postulacion = models.ForeignKey(
        PostulacionVoluntario,
        on_delete=models.CASCADE,
        related_name="documentos"
    )

    tipo_documento = models.CharField(
        max_length=20,
        choices=TipoDocumento.choices
    )

    archivo = models.FileField(
        upload_to="documentos_voluntariado/%Y/%m/"
    )

    fecha_adjunto = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_tipo_documento_display()} - {self.postulacion}"


class EvaluacionPostulacion(models.Model):

    class Resultado(models.TextChoices):
        APROBADA = "aprobada", "Aprobada"
        RECHAZADA = "rechazada", "Rechazada"

    id_evaluacion = models.AutoField(primary_key=True)

    postulacion = models.ForeignKey(
        PostulacionVoluntario,
        on_delete=models.CASCADE,
        related_name="evaluaciones"
    )

    evaluador = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="evaluaciones_voluntariado"
    )

    resultado = models.CharField(
        max_length=20,
        choices=Resultado.choices
    )

    observaciones = models.TextField(blank=True)

    fecha_evaluacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Evaluación de {self.postulacion}: {self.resultado}"


class InvitacionCuentaVoluntario(models.Model):

    postulacion = models.OneToOneField(
        PostulacionVoluntario,
        on_delete=models.CASCADE,
        related_name="invitacion_cuenta"
    )

    token_hash = models.CharField(max_length=64, unique=True)

    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_vencimiento = models.DateTimeField()

    fecha_uso = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Invitación para {self.postulacion.correo}"


class Profesional(models.Model):

    usuario = models.OneToOneField(
        "usuarios.Usuario",
        on_delete=models.PROTECT,
        related_name="profesional",
    )

    area = models.ForeignKey(
        "usuarios.AreaAtencion",
        on_delete=models.PROTECT,
        related_name="profesionales",
    )

    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Profesional"
        verbose_name_plural = "Profesionales"
        ordering = ["usuario__nombres", "usuario__apellidos"]

    def __str__(self):
        return f"{self.usuario} - {self.area}"
