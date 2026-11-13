from django.db import models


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