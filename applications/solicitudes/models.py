from django.conf import settings
from django.db import models
from django.db.models import Q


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
    beneficiario_registrado = models.ForeignKey(
        "Beneficiario",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="solicitudes_origen",
    )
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
    from django.conf import settings
    from django.core.files.storage import FileSystemStorage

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


class Beneficiario(models.Model):
    id_beneficiario = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(
        "usuarios.Usuario",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="beneficiarios",
    )
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    rut = models.CharField(max_length=12)
    tipo_beneficiario = models.CharField(max_length=50)
    vinculo_funcionario = models.CharField(max_length=100)
    funcionario_titular = models.ForeignKey(
        "usuarios.Usuario",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
                related_name="beneficiarios_titulares",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["funcionario_titular", "rut"],
                condition=Q(funcionario_titular__isnull=False),
                name="uniq_beneficiario_titular_rut",
            ),
            models.UniqueConstraint(
                fields=["usuario", "rut"],
                condition=Q(usuario__isnull=False),
                name="uniq_beneficiario_usuario_rut",
            ),
        ]

    def __str__(self):
        return f"{self.nombres} {self.apellidos}"


class SolicitudAtencion(models.Model):
    id_solicitud = models.AutoField(primary_key=True)
    solicitud_origen = models.OneToOneField(
        "Solicitud",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="solicitud_atencion",
    )
    solicitante = models.ForeignKey(
        "usuarios.Usuario",
        on_delete=models.CASCADE,
        related_name="solicitudes_realizadas",
    )
    beneficiario = models.ForeignKey(
        Beneficiario,
        on_delete=models.CASCADE,
        related_name="solicitudes_atencion",
    )
    area = models.ForeignKey(
        "usuarios.AreaAtencion",
        on_delete=models.CASCADE,
        related_name="solicitudes_atencion",
    )
    motivo_consulta = models.TextField()
    antecedentes = models.TextField()
    fecha_hora_recepcion = models.DateTimeField()
    estado_actual = models.CharField(max_length=50)

    def __str__(self):
        return f"Solicitud {self.id_solicitud}"


class AsignacionProfesional(models.Model):
    id_asignacion = models.AutoField(primary_key=True)
    solicitud = models.ForeignKey(
        SolicitudAtencion,
        on_delete=models.CASCADE,
        related_name="asignaciones",
    )
    profesional = models.ForeignKey(
        "usuarios.Usuario",
        on_delete=models.CASCADE,
        related_name="asignaciones_recibidas",
    )
    asignador = models.ForeignKey(
        "usuarios.Usuario",
        on_delete=models.CASCADE,
        related_name="asignaciones_realizadas",
    )
    fecha_asignacion = models.DateField()
    estado_asignacion = models.CharField(max_length=50)

    def __str__(self):
        return f"Asignacion {self.id_asignacion}"


class Atencion(models.Model):
    id_atencion = models.AutoField(primary_key=True)
    solicitud = models.ForeignKey(
        SolicitudAtencion,
        on_delete=models.CASCADE,
        related_name="atenciones",
    )
    profesional = models.ForeignKey(
        "usuarios.Usuario",
        on_delete=models.CASCADE,
        related_name="atenciones_registradas",
    )
    beneficiario = models.ForeignKey(
        Beneficiario,
        on_delete=models.CASCADE,
        related_name="atenciones",
    )
    fecha_atencion = models.DateField()
    hora_atencion = models.TimeField()
    tipo_atencion = models.CharField(max_length=100)
    activa = models.BooleanField(default=True)
    realizada = models.BooleanField(default=False)
    fecha_confirmacion = models.DateTimeField(null=True, blank=True)
    # True cuando el profesional indicó que la atención no se realizó (distinto de anularla).
    no_realizada = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["solicitud"],
                condition=Q(activa=True),
                name="uniq_atencion_activa_por_solicitud",
            )
        ]

    def __str__(self):
        return f"Atencion {self.id_atencion}"


class VinculoProfesional(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vinculo_profesional",
    )
    usuario = models.OneToOneField(
        "usuarios.Usuario",
        on_delete=models.CASCADE,
        related_name="vinculo_profesional",
    )

    def __str__(self):
        return f"{self.user} - {self.usuario}"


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
        return f"Solicitud {self.solicitud_id} asignada a {self.profesional}"


class RevisionSolicitud(models.Model):
    solicitud = models.OneToOneField(
        Solicitud,
        on_delete=models.CASCADE,
        related_name="revision",
    )
    resultado = models.CharField(
        max_length=20,
        choices=[("aprobada", "Aprobada"), ("rechazada", "Rechazada")],
    )
    observaciones = models.TextField(blank=True)
    fecha_evaluacion = models.DateTimeField(
        auto_now_add=True,
        db_column="fecha_revision",
    )
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    revisado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="solicitudes_revision_evaluador",
    )

    def __str__(self):
        return f"Notificación de solicitud {self.solicitud_id}"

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
        choices=[
            ("recibida", "Recibida"),
            ("revisada", "Revisada"),
            ("aprobada", "Aprobada"),
            ("rechazada", "Rechazada"),
        ],
    )
    mensaje = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    leida = models.BooleanField(default=False)

    class Meta:
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return f"Notificación de solicitud {self.solicitud_id}"


class AccesoSolicitudes(models.Model):
    todas_las_areas = models.BooleanField(default=False)
    area = models.ForeignKey(
        "usuarios.AreaAtencion",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="acceso_solicitudes",
    )

    class Meta:
        verbose_name = "Acceso a solicitudes"
        verbose_name_plural = "Accesos a solicitudes"


class DisponibilidadProfesional(models.Model):
    """Bloque semanal en que un profesional puede atender (ej.: lunes de 09:00 a 13:00)."""

    class DiaSemana(models.IntegerChoices):
        LUNES = 0, "Lunes"
        MARTES = 1, "Martes"
        MIERCOLES = 2, "Miércoles"
        JUEVES = 3, "Jueves"
        VIERNES = 4, "Viernes"
        SABADO = 5, "Sábado"
        DOMINGO = 6, "Domingo"

    class DuracionAtencion(models.IntegerChoices):
        TREINTA = 30, "30 minutos"
        CUARENTA_Y_CINCO = 45, "45 minutos"
        SESENTA = 60, "1 hora"

    id_disponibilidad = models.AutoField(primary_key=True)
    profesional = models.ForeignKey(
        "usuarios.Usuario",
        on_delete=models.CASCADE,
        related_name="disponibilidades",
    )
    dia_semana = models.PositiveSmallIntegerField(choices=DiaSemana.choices)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    duracion_minutos = models.PositiveSmallIntegerField(
        choices=DuracionAtencion.choices,
        default=DuracionAtencion.SESENTA,
    )
    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ["dia_semana", "hora_inicio"]
        constraints = [
            models.CheckConstraint(
                condition=Q(hora_fin__gt=models.F("hora_inicio")),
                name="disponibilidad_fin_mayor_inicio",
            )
        ]

    def __str__(self):
        return (
            f"{self.profesional} - {self.get_dia_semana_display()} "
            f"{self.hora_inicio:%H:%M}-{self.hora_fin:%H:%M}"
        )

    def bloques(self):
        """Devuelve la lista de horas de inicio de cada atención dentro del bloque."""
        from datetime import datetime, timedelta

        base = datetime(2000, 1, 1)
        actual = datetime.combine(base, self.hora_inicio)
        fin = datetime.combine(base, self.hora_fin)
        paso = timedelta(minutes=self.duracion_minutos)
        horas = []
        while actual + paso <= fin:
            horas.append(actual.time())
            actual += paso
        return horas
