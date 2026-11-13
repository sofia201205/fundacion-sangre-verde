from django.conf import settings
from django.db import models


class AreaAtencion(models.Model):
    id_area = models.AutoField(primary_key=True)
    nombre_area = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    estado_area = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre_area


class Rol(models.Model):
    id_rol = models.AutoField(primary_key=True)
    nombre_rol = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre_rol


class Usuario(models.Model):
    cuenta = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="perfil_solicitante",
    )
    id_usuario = models.AutoField(primary_key=True)
    rol = models.ForeignKey(Rol, on_delete=models.CASCADE)
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    rut = models.CharField(max_length=12, unique=True)
    ciudad_residencia = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)
    telefono = models.CharField(max_length=20)
    contrasena_hash = models.CharField(max_length=255)
    tipo_solicitante = models.CharField(max_length=50)
    estado_cuenta = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombres} {self.apellidos}"