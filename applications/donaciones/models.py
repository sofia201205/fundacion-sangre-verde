from django.db import models
import uuid

class AportanteMensual(models.Model):
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)  # RF25: Validar y rechazar correo ya registrado
    acepta_datos = models.BooleanField(default=True)
    estado = models.BooleanField(default=True)  # True = activo, False = cancelado (RF27)
    token_cancelacion = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombres} {self.apellidos} ({self.correo})"

class RecordatorioAporte(models.Model):
    aportante = models.ForeignKey(AportanteMensual, on_delete=models.CASCADE, related_name='recordatorios')
    fecha_envio = models.DateTimeField(auto_now_add=True)
    mensaje = models.TextField()
    estado = models.CharField(max_length=30, default='Enviado')

    def __str__(self):
        return f"Recordatorio a {self.aportante.correo} - {self.fecha_envio:%d/%m/%Y}"

class ConfiguracionAportes(models.Model):
    titular = models.CharField(max_length=150, default="Fundación Sangre Verde")
    rut = models.CharField(max_length=20)
    banco = models.CharField(max_length=100)
    tipo_cuenta = models.CharField(max_length=50)
    numero_cuenta = models.CharField(max_length=50)
    correo_contacto = models.EmailField()
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    CAMPOS_REQUERIDOS = ('titular', 'rut', 'banco', 'tipo_cuenta', 'numero_cuenta', 'correo_contacto')

    class Meta:
        verbose_name = "Configuración de Aportes"
        verbose_name_plural = "Configuración de Aportes"

    def datos_completos(self):
        return all(bool((getattr(self, campo) or '').strip()) for campo in self.CAMPOS_REQUERIDOS)

    @classmethod
    def obtener_vigente_valida(cls):
        config = cls.objects.order_by('-fecha_actualizacion', '-id').first()
        if config and config.datos_completos():
            return config
        return None

    def __str__(self):
        return f"{self.titular} - {self.banco} ({self.numero_cuenta})"

