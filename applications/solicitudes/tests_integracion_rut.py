from django.contrib.auth.models import User
from django.urls import reverse

from applications.voluntarios.models import Profesional

from .models import Beneficiario, Solicitud, SolicitudAtencion
from .tests_reserva import ReservaBase


from .tests_documentos_solicitud import DocumentosDePrueba


class IntegracionRutTitularTests(DocumentosDePrueba, ReservaBase):
    def preparar_ruts(self, usuario, historico):
        self.solicitante.rut = usuario
        self.solicitante.save(update_fields=["rut"])
        self.beneficiario.rut = historico
        self.beneficiario.nombres = "Nombre histórico"
        self.beneficiario.save(update_fields=["rut", "nombres"])
        self.originales = self.registros()

    def registros(self):
        return list(Beneficiario.objects.order_by("pk").values())

    def crear_solicitud(self):
        return self.client.post(
            reverse("solicitudes:nueva_solicitud"),
            {
                "area": self.area.pk,
                **self.documentos(),
                "motivo": "Solicitud de apoyo profesional",
                "antecedentes": "Antecedentes de prueba",
                "tipo_beneficiario": "titular",
            },
        )

    def verificar_creacion(self):
        respuesta = self.crear_solicitud()
        self.assertEqual(respuesta.status_code, 302)
        nueva = Solicitud.objects.exclude(pk=self.solicitud.pk).get()
        self.assertEqual(nueva.beneficiario_registrado_id, self.beneficiario.pk)
        self.assertEqual(self.registros(), self.originales)

    def verificar_asignacion(self):
        # Solicitud antigua aprobada, todavía sin vínculo al beneficiario.
        self.assertIsNone(self.solicitud.beneficiario_registrado_id)
        profesional = Profesional.objects.create(
            usuario=self.profesional, area=self.area, activo=True,
        )
        cuenta = User.objects.create_superuser(
            username="admin_rut", email=self.otro_solicitante.correo,
            password=None,
        )
        self.client.force_login(cuenta)
        respuesta = self.client.post(
            reverse("solicitudes:asignar_profesional", args=[self.solicitud.pk]),
            {"profesional": profesional.pk},
        )
        self.assertEqual(respuesta.status_code, 302)
        atencion = SolicitudAtencion.objects.get(solicitud_origen=self.solicitud)
        self.assertEqual(atencion.beneficiario_id, self.beneficiario.pk)
        self.assertEqual(self.registros(), self.originales)

    def test_creacion_reutiliza_normalizado(self):
        self.preparar_ruts("12.345.678-5", "12345678-5")
        self.verificar_creacion()

    def test_creacion_reutiliza_historico_con_puntos(self):
        self.preparar_ruts("12345678-5", "12.345.678-5")
        self.verificar_creacion()

    def test_asignacion_reutiliza_normalizado(self):
        self.preparar_ruts("12.345.678-5", "12345678-5")
        self.verificar_asignacion()

    def test_asignacion_reutiliza_historico_con_puntos(self):
        self.preparar_ruts("12345678-5", "12.345.678-5")
        self.verificar_asignacion()

    def test_creacion_no_reutiliza_titular_de_otro_usuario(self):
        self.preparar_ruts("12.345.678-5", "12345678-5")
        self.beneficiario.usuario = self.otro_solicitante
        self.beneficiario.save(update_fields=["usuario"])
        respuesta = self.crear_solicitud()
        self.assertEqual(respuesta.status_code, 302)
        nueva = Solicitud.objects.exclude(pk=self.solicitud.pk).get()
        titular = Beneficiario.objects.get(usuario=self.solicitante)
        self.assertEqual(nueva.beneficiario_registrado_id, titular.pk)
        self.assertEqual(titular.rut, "12345678-5")
        self.beneficiario.refresh_from_db()
        self.assertEqual(self.beneficiario.usuario_id, self.otro_solicitante.pk)
