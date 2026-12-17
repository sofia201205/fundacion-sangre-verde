from django.test import TestCase

# Create your tests here.

from django.test import TestCase
from django.contrib.auth.models import User, Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from applications.usuarios.models import AreaAtencion, Usuario, Rol
from applications.voluntarios.models import (
    PostulacionVoluntario,
    DocumentoPostulacion,
    EvaluacionPostulacion,
)
from applications.voluntarios.forms import PostulacionVoluntarioForm


class PostulacionVoluntarioFormTests(TestCase):
    """Pruebas de validación del formulario de postulación."""

    def setUp(self):
        self.area = AreaAtencion.objects.create(
            nombre_area="Medio ambiente",
            descripcion="Área de prueba",
            estado_area=True,
        )

    def datos_validos(self):
        return {
            "nombres": "Juan",
            "apellidos": "Pérez",
            "rut": "12.345.678-5",
            "correo": "juan@example.com",
            "prefijo_telefono": "9",
            "numero_telefono": "12345678",
            "area_interes": self.area.pk,
            "antecedentes_generales": "Experiencia de prueba",
            "motivacion": "Deseo colaborar con la fundación",
        }

    def archivos_validos(self):
        return {
            "certificado_antecedentes": SimpleUploadedFile(
                "antecedentes.pdf",
                b"Documento de prueba",
                content_type="application/pdf",
            ),
            "certificado_titulo": SimpleUploadedFile(
                "titulo.pdf",
                b"Documento de prueba",
                content_type="application/pdf",
            ),
            "curriculum_vitae": SimpleUploadedFile(
                "curriculum.pdf",
                b"Documento de prueba",
                content_type="application/pdf",
            ),
        }

    def test_campos_obligatorios(self):
        form = PostulacionVoluntarioForm(data={})

        self.assertFalse(form.is_valid())

        campos_obligatorios = [
            "nombres",
            "apellidos",
            "rut",
            "correo",
            "prefijo_telefono",
            "numero_telefono",
            "area_interes",
            "antecedentes_generales",
            "motivacion",
        ]

        for campo in campos_obligatorios:
            with self.subTest(campo=campo):
                self.assertIn(campo, form.errors)

    def test_documentos_obligatorios(self):
        form = PostulacionVoluntarioForm(data={})

        self.assertFalse(form.is_valid())

        for campo in [
            "certificado_antecedentes",
            "certificado_titulo",
            "curriculum_vitae",
        ]:
            with self.subTest(campo=campo):
                self.assertIn(campo, form.errors)

    def test_rut_valido_con_puntos(self):
        datos = self.datos_validos()
        form = PostulacionVoluntarioForm(
            data=datos,
            files=self.archivos_validos(),
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_rut_valido_sin_puntos(self):
        datos = self.datos_validos()
        datos["rut"] = "12345678-5"

        form = PostulacionVoluntarioForm(
            data=datos,
            files=self.archivos_validos(),
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_rut_con_digito_verificador_incorrecto(self):
        datos = self.datos_validos()
        datos["rut"] = "12.345.678-9"

        form = PostulacionVoluntarioForm(
            data=datos,
            files=self.archivos_validos(),
        )

        self.assertFalse(form.is_valid())
        self.assertIn("rut", form.errors)

    def test_rut_con_formato_incorrecto(self):
        datos = self.datos_validos()
        datos["rut"] = "123456785"

        form = PostulacionVoluntarioForm(
            data=datos,
            files=self.archivos_validos(),
        )

        self.assertFalse(form.is_valid())
        self.assertIn("rut", form.errors)

    def test_rut_valido_con_k(self):
        datos = self.datos_validos()
        datos["rut"] = "1.000.005-K"

        form = PostulacionVoluntarioForm(
            data=datos,
            files=self.archivos_validos(),
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_correo_valido(self):
        datos = self.datos_validos()

        form = PostulacionVoluntarioForm(
            data=datos,
            files=self.archivos_validos(),
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_correo_invalido(self):
        datos = self.datos_validos()
        datos["correo"] = "correo-invalido"

        form = PostulacionVoluntarioForm(
            data=datos,
            files=self.archivos_validos(),
        )

        self.assertFalse(form.is_valid())
        self.assertIn("correo", form.errors)

    def test_solo_muestra_areas_activas(self):
        area_inactiva = AreaAtencion.objects.create(
            nombre_area="Área inactiva",
            estado_area=False,
        )

        form = PostulacionVoluntarioForm()

        areas_disponibles = form.fields["area_interes"].queryset

        self.assertIn(self.area, areas_disponibles)
        self.assertNotIn(area_inactiva, areas_disponibles)

    def test_guardar_postulacion_y_documentos(self):
        form = PostulacionVoluntarioForm(
            data=self.datos_validos(),
            files=self.archivos_validos(),
        )

        self.assertTrue(form.is_valid(), form.errors)

        postulacion = form.save()

        self.assertEqual(
            postulacion.telefono,
            "+569 12345678",
        )

        self.assertEqual(
            postulacion.estado,
            PostulacionVoluntario.Estado.PENDIENTE,
        )


class PermisosPostulacionTests(TestCase):
    """Pruebas de acceso y permisos de las vistas."""

    def setUp(self):
        self.usuario = User.objects.create_user(
            username="usuario_prueba",
            email="usuario@example.com",
            password="Prueba12345",
        )

        self.area = AreaAtencion.objects.create(
            nombre_area="Medio ambiente",
            estado_area=True,
        )

        self.postulacion = PostulacionVoluntario.objects.create(
            nombres="Juan",
            apellidos="Pérez",
            rut="12.345.678-5",
            correo="juan@example.com",
            telefono="+569 12345678",
            area_interes=self.area,
            antecedentes_generales="Experiencia de prueba",
            motivacion="Deseo colaborar",
        )

    def crear_administrador(self, con_permiso_documentos=False):
        rol = Rol.objects.create(
            nombre_rol="Administrador general",
        )
        correo = "admin@example.com"

        administrador = User.objects.create_user(
            username="administrador_prueba",
            email=correo,
            password="Prueba12345",
        )

        Usuario.objects.create(
            rol=rol,
            nombres="Administrador",
            apellidos="Prueba",
            rut="11.111.111-1",
            ciudad_residencia="La Serena",
            correo=correo,
            telefono="+56912345678",
            contrasena_hash="hash_prueba",
            tipo_solicitante="Interno",
            estado_cuenta=True,
        )

        if con_permiso_documentos:
            permiso = Permission.objects.get(
                content_type__app_label="voluntarios",
                codename="view_documentopostulacion",
            )
            administrador.user_permissions.add(permiso)

        return administrador

    def test_consultar_postulaciones_requiere_login(self):
        self.client.logout()
        respuesta = self.client.get(
            reverse("consultar_postulaciones"),
            HTTP_HOST="localhost",
        )
        self.assertEqual(respuesta.status_code, 302)

    def test_evaluar_postulacion_requiere_login(self):
        self.client.logout()
        respuesta = self.client.get(
            reverse("evaluar_postulacion", args=[self.postulacion.pk]),
            HTTP_HOST="localhost",
        )
        self.assertEqual(respuesta.status_code, 302)

    def test_usuario_sin_permiso_no_consulta_postulaciones(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(
            reverse("consultar_postulaciones"),
            HTTP_HOST="localhost",
        )
        self.assertEqual(respuesta.status_code, 403)

    def test_usuario_sin_permiso_no_evalua_postulacion(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("evaluar_postulacion", args=[self.postulacion.pk]),
            {
                "resultado": EvaluacionPostulacion.Resultado.APROBADA,
                "observaciones": "Prueba",
            },
            HTTP_HOST="localhost",
        )
        self.assertEqual(respuesta.status_code, 403)

    def test_descargar_documento_sin_permiso(self):
        documento = DocumentoPostulacion.objects.create(
            postulacion=self.postulacion,
            tipo_documento=DocumentoPostulacion.TipoDocumento.CV,
            archivo=SimpleUploadedFile(
                "curriculum.pdf",
                b"Documento ficticio",
                content_type="application/pdf",
            ),
        )
        administrador = self.crear_administrador()
        self.client.force_login(administrador)
        respuesta = self.client.get(
            reverse("ver_documento_postulacion", args=[documento.pk]),
            HTTP_HOST="localhost",
        )
        self.assertEqual(respuesta.status_code, 403)

    def test_descargar_documento_con_permiso(self):
        documento = DocumentoPostulacion.objects.create(
            postulacion=self.postulacion,
            tipo_documento=DocumentoPostulacion.TipoDocumento.CV,
            archivo=SimpleUploadedFile(
                "curriculum.pdf",
                b"Documento ficticio",
                content_type="application/pdf",
            ),
        )
        administrador = self.crear_administrador(
            con_permiso_documentos=True
        )
        self.client.force_login(administrador)
        respuesta = self.client.get(
            reverse("ver_documento_postulacion", args=[documento.pk]),
            HTTP_HOST="localhost",
        )
        self.assertEqual(respuesta.status_code, 200)


class EvaluacionPostulacionTests(TestCase):
    """Pruebas del flujo de aprobación y rechazo."""

    def setUp(self):
        self.area = AreaAtencion.objects.create(
            nombre_area="Medio ambiente",
            estado_area=True,
        )

        rol = Rol.objects.create(
            nombre_rol="Administrador general",
        )
        correo = "coordinador@example.com"

        self.evaluador = User.objects.create_user(
            username="coordinador_prueba",
            email=correo,
            password="Prueba12345",
        )

        Usuario.objects.create(
            rol=rol,
            nombres="Coordinador",
            apellidos="Prueba",
            rut="22.222.222-2",
            ciudad_residencia="La Serena",
            correo=correo,
            telefono="+56912345678",
            contrasena_hash="hash_prueba",
            tipo_solicitante="Interno",
            estado_cuenta=True,
        )

        self.postulacion = PostulacionVoluntario.objects.create(
            nombres="María",
            apellidos="González",
            rut="11.111.111-1",
            correo="maria@example.com",
            telefono="+569 12345678",
            area_interes=self.area,
            antecedentes_generales="Experiencia ficticia",
            motivacion="Deseo colaborar",
        )

        self.client.force_login(self.evaluador)

    def test_aprobar_postulacion(self):
        respuesta = self.client.post(
            reverse("evaluar_postulacion", args=[self.postulacion.pk]),
            {
                "resultado": EvaluacionPostulacion.Resultado.APROBADA,
                "observaciones": "Postulación aprobada en prueba.",
            },
            HTTP_HOST="localhost",
        )
        self.postulacion.refresh_from_db()
        self.assertEqual(
            self.postulacion.estado,
            PostulacionVoluntario.Estado.APROBADA,
        )
        self.assertEqual(respuesta.status_code, 302)
        evaluacion = EvaluacionPostulacion.objects.get(
            postulacion=self.postulacion
        )
        self.assertEqual(evaluacion.evaluador, self.evaluador)

    def test_rechazar_postulacion(self):
        respuesta = self.client.post(
            reverse("evaluar_postulacion", args=[self.postulacion.pk]),
            {
                "resultado": EvaluacionPostulacion.Resultado.RECHAZADA,
                "observaciones": "Postulación rechazada en prueba.",
            },
            HTTP_HOST="localhost",
        )
        self.postulacion.refresh_from_db()
        self.assertEqual(
            self.postulacion.estado,
            PostulacionVoluntario.Estado.RECHAZADA,
        )
        self.assertEqual(respuesta.status_code, 302)
        evaluacion = EvaluacionPostulacion.objects.get(
            postulacion=self.postulacion
        )
        self.assertEqual(evaluacion.evaluador, self.evaluador)


class PostulacionesDuplicadasTests(TestCase):
    """Pruebas para impedir postulaciones activas duplicadas."""

    def setUp(self):
        self.area = AreaAtencion.objects.create(
            nombre_area="Medio ambiente",
            estado_area=True,
        )

    def datos_validos(self):
        return {
            "nombres": "María",
            "apellidos": "González",
            "rut": "12.345.678-5",
            "correo": "maria@example.com",
            "prefijo_telefono": "9",
            "numero_telefono": "12345678",
            "area_interes": self.area.pk,
            "antecedentes_generales": "Experiencia de prueba",
            "motivacion": "Deseo colaborar con la fundación",
        }

    def archivos_validos(self):
        return {
            "certificado_antecedentes": SimpleUploadedFile(
                "antecedentes.pdf",
                b"Documento de prueba",
                content_type="application/pdf",
            ),
            "certificado_titulo": SimpleUploadedFile(
                "titulo.pdf",
                b"Documento de prueba",
                content_type="application/pdf",
            ),
            "curriculum_vitae": SimpleUploadedFile(
                "curriculum.pdf",
                b"Documento de prueba",
                content_type="application/pdf",
            ),
        }

    def crear_postulacion(self, **datos):
        valores = {
            "nombres": "Juan",
            "apellidos": "Pérez",
            "rut": "12.345.678-5",
            "correo": "juan@example.com",
            "telefono": "+569 12345678",
            "area_interes": self.area,
            "antecedentes_generales": "Experiencia",
            "motivacion": "Deseo colaborar",
            "estado": PostulacionVoluntario.Estado.PENDIENTE,
        }
        valores.update(datos)
        return PostulacionVoluntario.objects.create(**valores)

    def crear_formulario(self, datos=None):
        return PostulacionVoluntarioForm(
            data=datos or self.datos_validos(),
            files=self.archivos_validos(),
        )

    def test_no_permite_rut_duplicado_activo(self):
        self.crear_postulacion()

        datos = self.datos_validos()
        datos["rut"] = "12.345.678-5"
        datos["correo"] = "otro@example.com"

        form = self.crear_formulario(datos)

        self.assertFalse(form.is_valid())
        self.assertIn("rut", form.errors)

    def test_no_permite_correo_duplicado_activo(self):
        self.crear_postulacion()

        datos = self.datos_validos()
        datos["rut"] = "11.111.111-1"
        datos["correo"] = "JUAN@example.com"

        form = self.crear_formulario(datos)

        self.assertFalse(form.is_valid())
        self.assertIn("correo", form.errors)

    def test_permite_repostular_si_anterior_fue_rechazada(self):
        self.crear_postulacion(
            estado=PostulacionVoluntario.Estado.RECHAZADA,
        )

        form = self.crear_formulario()

        self.assertTrue(form.is_valid(), form.errors)

    def test_no_permite_rut_duplicado_aprobado(self):
        self.crear_postulacion(
            estado=PostulacionVoluntario.Estado.APROBADA,
        )

        datos = self.datos_validos()
        datos["correo"] = "otro@example.com"

        form = self.crear_formulario(datos)

        self.assertFalse(form.is_valid())
        self.assertIn("rut", form.errors)

    def test_normaliza_rut_y_correo_al_guardar(self):
        postulacion = self.crear_postulacion(
            rut="12.345.678-5",
            correo=" JUAN@EXAMPLE.COM ",
            estado=PostulacionVoluntario.Estado.RECHAZADA,
        )

        self.assertEqual(postulacion.rut, "12345678-5")
        self.assertEqual(postulacion.correo, "juan@example.com")
