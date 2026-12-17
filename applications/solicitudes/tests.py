from datetime import date, datetime, time

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from applications.usuarios.models import AreaAtencion, Rol, Usuario

from .tests_documentos_solicitud import DocumentosDePrueba
from .models import (
    AsignacionProfesional,
    Atencion,
    Beneficiario,
    SolicitudAtencion,
    VinculoProfesional,
)


class AccesoSolicitudesTests(TestCase):
    def setUp(self):
        self.rol_profesional = Rol.objects.create(
            nombre_rol="Profesional", descripcion=""
        )
        self.rol_otro = Rol.objects.create(nombre_rol="Solicitante", descripcion="")
        self.area = AreaAtencion.objects.create(nombre_area="Psicología", descripcion="")

        self.usuario_profesional = Usuario.objects.create(
            rol=self.rol_profesional,
            nombres="Ana",
            apellidos="Pérez",
            rut="11.111.111-1",
            ciudad_residencia="Santiago",
            correo="ana@example.com",
            telefono="123456789",
            contrasena_hash="hash",
            tipo_solicitante="Funcionario",
            estado_cuenta=True,
        )
        self.auth_user = User.objects.create_user(
            username="ana", password="pass12345", is_active=True
        )
        self.vinculo = VinculoProfesional.objects.create(
            user=self.auth_user, usuario=self.usuario_profesional
        )

        self.beneficiario = Beneficiario.objects.create(
            nombres="Bene",
            apellidos="Ficiario",
            rut="22.222.222-2",
            tipo_beneficiario="Titular",
            vinculo_funcionario="Titular",
        )
        self.solicitud = SolicitudAtencion.objects.create(
            solicitante=self.usuario_profesional,
            beneficiario=self.beneficiario,
            area=self.area,
            motivo_consulta="Motivo",
            antecedentes="Antecedentes",
            fecha_hora_recepcion=timezone.make_aware(datetime(2026, 1, 1, 10, 0)),
            estado_actual="Pendiente",
        )
        self.asignacion = AsignacionProfesional.objects.create(
            solicitud=self.solicitud,
            profesional=self.usuario_profesional,
            asignador=self.usuario_profesional,
            fecha_asignacion=date(2026, 1, 1),
            estado_asignacion="Asignada",
        )
        self.atencion = Atencion.objects.create(
            solicitud=self.solicitud,
            profesional=self.usuario_profesional,
            beneficiario=self.beneficiario,
            fecha_atencion=date(2026, 1, 2),
            hora_atencion=time(9, 0),
            tipo_atencion="Consulta",
            activa=True,
        )

        self.url_asignadas = reverse("solicitudes:solicitudes_asignadas")
        self.url_historial = reverse("solicitudes:historial_atenciones")
        self.url_detalle = reverse(
            "solicitudes:detalle_solicitud", args=[self.solicitud.id_solicitud]
        )
        self.url_registrar = reverse(
            "solicitudes:registrar_atencion", args=[self.solicitud.id_solicitud]
        )
        self.url_editar = reverse(
            "solicitudes:editar_atencion", args=[self.atencion.id_atencion]
        )

    def test_acceso_permitido_profesional_vinculado_activo(self):
        self.client.login(username="ana", password="pass12345")
        for url in [self.url_asignadas, self.url_historial, self.url_detalle, self.url_editar]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, url)

    def test_denegado_usuario_no_autenticado(self):
        resp = self.client.get(self.url_asignadas)
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("solicitudes:ingresar"), resp.url)

    def test_denegado_auth_user_inactivo(self):
        self.auth_user.is_active = False
        self.auth_user.save()
        logged_in = self.client.login(username="ana", password="pass12345")
        self.assertFalse(logged_in)
        resp = self.client.get(self.url_asignadas)
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("solicitudes:ingresar"), resp.url)

    def test_denegado_sin_vinculo(self):
        otro = User.objects.create_user(username="otro", password="pass12345")
        self.client.login(username="otro", password="pass12345")
        resp = self.client.get(self.url_asignadas)
        self.assertEqual(resp.status_code, 403)

    def test_denegado_rol_no_profesional(self):
        self.usuario_profesional.rol = self.rol_otro
        self.usuario_profesional.save()
        self.client.login(username="ana", password="pass12345")
        resp = self.client.get(self.url_asignadas)
        self.assertEqual(resp.status_code, 403)

    def test_denegado_estado_cuenta_inactivo(self):
        self.usuario_profesional.estado_cuenta = False
        self.usuario_profesional.save()
        self.client.login(username="ana", password="pass12345")
        resp = self.client.get(self.url_asignadas)
        self.assertEqual(resp.status_code, 403)

    def _crear_otro_profesional(self):
        usuario_otro = Usuario.objects.create(
            rol=self.rol_profesional,
            nombres="Luis",
            apellidos="Gómez",
            rut="33.333.333-3",
            ciudad_residencia="Valparaíso",
            correo="luis@example.com",
            telefono="987654321",
            contrasena_hash="hash",
            tipo_solicitante="Funcionario",
            estado_cuenta=True,
        )
        auth_otro = User.objects.create_user(
            username="luis", password="pass12345", is_active=True
        )
        VinculoProfesional.objects.create(user=auth_otro, usuario=usuario_otro)
        return usuario_otro

    def test_editar_denegado_otro_profesional(self):
        self._crear_otro_profesional()
        self.client.login(username="luis", password="pass12345")
        resp = self.client.get(self.url_editar)
        self.assertEqual(resp.status_code, 404)

    def test_editar_denegado_atencion_historica_inactiva(self):
        self.atencion.activa = False
        self.atencion.save()
        self.client.login(username="ana", password="pass12345")
        resp = self.client.get(self.url_editar)
        self.assertEqual(resp.status_code, 403)

    def test_editar_denegado_asignacion_no_valida(self):
        self.asignacion.delete()
        self.client.login(username="ana", password="pass12345")
        resp = self.client.get(self.url_editar)
        self.assertEqual(resp.status_code, 403)

    def test_editar_denegado_asignacion_cancelada(self):
        self.asignacion.estado_asignacion = "Cancelada"
        self.asignacion.save()
        self.client.login(username="ana", password="pass12345")
        resp = self.client.get(self.url_editar)
        self.assertEqual(resp.status_code, 403)

    def test_editar_denegado_asignacion_anulada(self):
        self.asignacion.estado_asignacion = "Anulada"
        self.asignacion.save()
        self.client.login(username="ana", password="pass12345")
        resp = self.client.get(self.url_editar)
        self.assertEqual(resp.status_code, 403)

    def test_detalle_permite_gestionar_atencion_propia_activa_con_asignacion_vigente(self):
        self.client.login(username="ana", password="pass12345")
        resp = self.client.get(self.url_detalle)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, reverse("solicitudes:confirmar_atencion", args=[self.atencion.id_atencion]))

    def test_historial_no_muestra_editar_si_asignacion_no_vigente(self):
        self.asignacion.estado_asignacion = "s"
        self.asignacion.save()
        self.client.login(username="ana", password="pass12345")
        resp = self.client.get(self.url_historial)
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, reverse("solicitudes:editar_atencion", args=[self.atencion.id_atencion]))

    def test_asignadas_no_muestra_editar_si_asignacion_no_vigente(self):
        self.asignacion.estado_asignacion = "s"
        self.asignacion.save()
        self.client.login(username="ana", password="pass12345")
        resp = self.client.get(self.url_asignadas)
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, reverse("solicitudes:editar_atencion", args=[self.atencion.id_atencion]))

    def test_eliminar_atencion_logica_profesional_autorizado(self):
        self.client.login(username="ana", password="pass12345")
        url_eliminar = reverse("solicitudes:eliminar_atencion", args=[self.atencion.id_atencion])
        resp = self.client.post(url_eliminar)
        self.assertEqual(resp.status_code, 302)
        self.atencion.refresh_from_db()
        self.assertFalse(self.atencion.activa)
        self.assertTrue(Atencion.objects.filter(id_atencion=self.atencion.id_atencion).exists())

    def test_eliminar_denegado_get(self):
        self.client.login(username="ana", password="pass12345")
        url_eliminar = reverse("solicitudes:eliminar_atencion", args=[self.atencion.id_atencion])
        resp = self.client.get(url_eliminar)
        self.assertEqual(resp.status_code, 403)
        self.atencion.refresh_from_db()
        self.assertTrue(self.atencion.activa)

    def test_eliminar_denegado_otro_profesional(self):
        self._crear_otro_profesional()
        self.client.login(username="luis", password="pass12345")
        url_eliminar = reverse("solicitudes:eliminar_atencion", args=[self.atencion.id_atencion])
        resp = self.client.post(url_eliminar)
        self.assertEqual(resp.status_code, 404)
        self.atencion.refresh_from_db()
        self.assertTrue(self.atencion.activa)

    def test_eliminar_denegado_atencion_inactiva(self):
        self.atencion.activa = False
        self.atencion.save()
        self.client.login(username="ana", password="pass12345")
        url_eliminar = reverse("solicitudes:eliminar_atencion", args=[self.atencion.id_atencion])
        resp = self.client.post(url_eliminar)
        self.assertEqual(resp.status_code, 403)

    def test_eliminar_denegado_asignacion_no_vigente(self):
        self.asignacion.estado_asignacion = "Cancelada"
        self.asignacion.save()
        self.client.login(username="ana", password="pass12345")
        url_eliminar = reverse("solicitudes:eliminar_atencion", args=[self.atencion.id_atencion])
        resp = self.client.post(url_eliminar)
        self.assertEqual(resp.status_code, 403)
        self.atencion.refresh_from_db()
        self.assertTrue(self.atencion.activa)

class NuevaSolicitudFormularioTests(DocumentosDePrueba, TestCase):

    def setUp(self):
        super().setUp()
        self.area = AreaAtencion.objects.create(
            nombre_area="Psicologia",
            descripcion="Area de prueba",
            estado_area=True,
        )

    def datos_base(self):
        return {
            "area": self.area.pk,
            "motivo": "Solicitud de apoyo profesional",
            "antecedentes": "Antecedentes de prueba",
            "tipo_beneficiario": "titular",
        }

    def datos_familiar(self):
        datos = self.datos_base()
        datos.update({
            "tipo_beneficiario": "familiar",
            "nombres_familiar": "Maria",
            "apellidos_familiar": "Gonzalez",
            "rut_familiar": "12.345.678-5",
            "vinculo_familiar": "Hija",
        })
        return datos

    def test_formulario_titular_valido(self):
        from .forms import NuevaSolicitudForm

        form = NuevaSolicitudForm(data=self.datos_base(), files=self.documentos())

        self.assertTrue(form.is_valid(), form.errors)

    def test_formulario_familiar_valido(self):
        from .forms import NuevaSolicitudForm

        form = NuevaSolicitudForm(data=self.datos_familiar(), files=self.documentos())

        self.assertTrue(form.is_valid(), form.errors)

    def test_familiar_sin_datos_obligatorios(self):
        from .forms import NuevaSolicitudForm

        datos = self.datos_base()
        datos["tipo_beneficiario"] = "familiar"

        form = NuevaSolicitudForm(data=datos)

        self.assertFalse(form.is_valid())
        self.assertIn("nombres_familiar", form.errors)
        self.assertIn("apellidos_familiar", form.errors)
        self.assertIn("rut_familiar", form.errors)
        self.assertIn("vinculo_familiar", form.errors)

    def test_familiar_rut_invalido(self):
        from .forms import NuevaSolicitudForm

        datos = self.datos_familiar()
        datos["rut_familiar"] = "12.345.678-9"

        form = NuevaSolicitudForm(data=datos)

        self.assertFalse(form.is_valid())
        self.assertIn("rut_familiar", form.errors)

    def test_normalizacion_rut_familiar(self):
        from .forms import NuevaSolicitudForm

        form = NuevaSolicitudForm(data=self.datos_familiar(), files=self.documentos())

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(
            form.cleaned_data["rut_familiar"],
            "12345678-5",
        )

    def preparar_solicitante(self):
        rol = Rol.objects.create(
            nombre_rol="Solicitante",
            descripcion="Rol de prueba",
        )

        self.solicitante = Usuario.objects.create(
            rol=rol,
            nombres="Carlos",
            apellidos="Gonzalez",
            rut="11.111.111-1",
            ciudad_residencia="Coquimbo",
            correo="carlos@example.com",
            telefono="912345678",
            contrasena_hash="hash",
            tipo_solicitante="Funcionario",
            estado_cuenta=True,
        )

        usuario_auth = User.objects.create_user(
            username="carlos_prueba",
            email="carlos@example.com",
            password="Prueba12345",
        )

        self.client.force_login(usuario_auth)
        self.url_nueva = reverse("solicitudes:nueva_solicitud")

    def test_creacion_solicitud_titular(self):
        from .models import Solicitud

        self.preparar_solicitante()

        respuesta = self.client.post(
            self.url_nueva, {**self.datos_base(), **self.documentos()}
        )

        solicitud = Solicitud.objects.get(
            solicitante=self.solicitante
        )

        self.assertCountEqual(
            solicitud.documentos.values_list("nombre", flat=True),
            ["ticar.pdf", "cedula.pdf"],
        )
        self.assertRedirects(
            respuesta,
            reverse(
                "solicitudes:comprobante_solicitud",
                kwargs={"pk": solicitud.pk},
            ),
        )

        self.assertEqual(
            solicitud.estado, Solicitud.Estado.RECIBIDA
        )
        self.assertIsNotNone(solicitud.beneficiario_registrado)
        self.assertEqual(
            solicitud.beneficiario_registrado.usuario,
            self.solicitante,
        )

    def test_creacion_solicitud_familiar(self):
        from .models import Solicitud

        self.preparar_solicitante()

        respuesta = self.client.post(
            self.url_nueva, {**self.datos_familiar(), **self.documentos()}
        )

        solicitud = Solicitud.objects.get(
            solicitante=self.solicitante
        )

        self.assertCountEqual(
            solicitud.documentos.values_list("nombre", flat=True),
            ["ticar.pdf", "cedula.pdf"],
        )
        self.assertRedirects(
            respuesta,
            reverse(
                "solicitudes:comprobante_solicitud",
                kwargs={"pk": solicitud.pk},
            ),
        )

        beneficiario = solicitud.beneficiario_registrado

        self.assertIsNotNone(beneficiario)
        self.assertEqual(beneficiario.rut, "12345678-5")
        self.assertEqual(beneficiario.tipo_beneficiario, "Familiar")
        self.assertEqual(beneficiario.vinculo_funcionario, "Hija")
        self.assertEqual(
            beneficiario.funcionario_titular,
            self.solicitante,
        )

    def test_no_duplicar_beneficiario_familiar(self):
        from .models import Solicitud

        self.preparar_solicitante()

        datos = self.datos_familiar()

        respuesta1 = self.client.post(self.url_nueva, {**datos, **self.documentos()})

        datos["motivo"] = "Segunda solicitud familiar"
        datos["rut_familiar"] = "12345678-5"

        respuesta2 = self.client.post(self.url_nueva, {**datos, **self.documentos()})

        self.assertEqual(respuesta1.status_code, 302)
        self.assertEqual(respuesta2.status_code, 302)

        beneficiarios = Beneficiario.objects.filter(
            rut="12345678-5",
            funcionario_titular=self.solicitante,
        )

        self.assertEqual(beneficiarios.count(), 1)

        solicitudes = Solicitud.objects.filter(
            solicitante=self.solicitante,
        )

        self.assertEqual(solicitudes.count(), 2)
        self.assertEqual(
            solicitudes.filter(
                beneficiario_registrado=beneficiarios.get()
            ).count(),
            2,
        )

    def test_no_duplicar_beneficiario_titular(self):
        from .models import Solicitud

        self.preparar_solicitante()

        datos = self.datos_base()

        respuesta1 = self.client.post(self.url_nueva, {**datos, **self.documentos()})

        datos["motivo"] = "Segunda solicitud titular"

        respuesta2 = self.client.post(self.url_nueva, {**datos, **self.documentos()})

        self.assertEqual(respuesta1.status_code, 302)
        self.assertEqual(respuesta2.status_code, 302)

        beneficiarios = Beneficiario.objects.filter(
            usuario=self.solicitante,
            rut="11111111-1",
        )

        self.assertEqual(beneficiarios.count(), 1)

        solicitudes = Solicitud.objects.filter(
            solicitante=self.solicitante,
        )

        self.assertEqual(solicitudes.count(), 2)
        self.assertEqual(
            solicitudes.filter(
                beneficiario_registrado=beneficiarios.get()
            ).count(),
            2,
        )