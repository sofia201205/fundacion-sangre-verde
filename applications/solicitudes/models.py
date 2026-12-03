from django.conf import settings
from django.db import models
from django.db.models import Q

from applications.usuarios.models import AreaAtencion, Usuario


class Beneficiario(models.Model):
    id_beneficiario = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(
        Usuario,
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
        Usuario,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="beneficiarios_titulares",
    )

    def __str__(self):
        return f"{self.nombres} {self.apellidos}"


class SolicitudAtencion(models.Model):
    id_solicitud = models.AutoField(primary_key=True)
    solicitante = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="solicitudes_realizadas",
    )
    beneficiario = models.ForeignKey(
        Beneficiario,
        on_delete=models.CASCADE,
        related_name="solicitudes_atencion",
    )
    area = models.ForeignKey(
        AreaAtencion,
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
    ESTADOS_VIGENTES = ("Asignada",)

    id_asignacion = models.AutoField(primary_key=True)
    solicitud = models.ForeignKey(
        SolicitudAtencion,
        on_delete=models.CASCADE,
        related_name="asignaciones",
    )
    profesional = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="asignaciones_recibidas",
    )
    asignador = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="asignaciones_realizadas",
    )
    fecha_asignacion = models.DateField()
    estado_asignacion = models.CharField(max_length=50)

    def __str__(self):
        return f"Asignación {self.id_asignacion}"


class Atencion(models.Model):
    id_atencion = models.AutoField(primary_key=True)
    solicitud = models.ForeignKey(
        SolicitudAtencion,
        on_delete=models.CASCADE,
        related_name="atenciones",
    )
    profesional = models.ForeignKey(
        Usuario,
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

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["solicitud"],
                condition=Q(activa=True),
                name="uniq_atencion_activa_por_solicitud",
            )
        ]

    def __str__(self):
        return f"Atención {self.id_atencion}"


class VinculoProfesional(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vinculo_profesional",
    )
    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        related_name="vinculo_profesional",
    )

    def __str__(self):
        return f"{self.user} - {self.usuario}"
