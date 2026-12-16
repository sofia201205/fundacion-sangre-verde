from io import StringIO

from django.contrib import admin
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from applications.usuarios.models import AreaAtencion, Rol

from .forms import NuevaSolicitudForm
from .models import Solicitud
from .tests_reserva import crear_usuario


class AreasAtencionTests(TestCase):

    def setUp(self):
        rol, _ = Rol.objects.get_or_create(
            nombre_rol="Solicitante",
            defaults={"descripcion": ""},
        )

        self.solicitante = crear_usuario(
            rol, 1, "solicitante@example.com"
        )

        self.activa = AreaAtencion.objects.create(
            nombre_area="Psicología",
            descripcion="",
            estado_area=True,
        )

        self.inactiva = AreaAtencion.objects.create(
            nombre_area="Área de prueba",
            descripcion="",
            estado_area=False,
        )

    def ejecutar_configuracion(self, **opciones):
        salida = StringIO()

        call_command(
            "configurar_areas_oficiales",
            stdout=salida,
            **opciones,
        )

        return salida.getvalue()

    def test_muestra_area_activa(self):
        formulario = NuevaSolicitudForm()

        self.assertIn(
            self.activa,
            formulario.fields["area"].queryset,
        )

    def test_oculta_area_inactiva(self):
        formulario = NuevaSolicitudForm()

        self.assertNotIn(
            self.inactiva,
            formulario.fields["area"].queryset,
        )

    def test_rechaza_seleccion_area_inactiva(self):
        formulario = NuevaSolicitudForm()

        with self.assertRaises(ValidationError):
            formulario.fields["area"].clean(
                self.inactiva.pk
            )

    def test_permite_seleccion_area_activa(self):
        formulario = NuevaSolicitudForm()

        resultado = formulario.fields["area"].clean(
            self.activa.pk
        )

        self.assertEqual(resultado, self.activa)

    def test_desactivar_area_impide_nueva_seleccion(self):
        self.activa.estado_area = False
        self.activa.save(update_fields=["estado_area"])

        formulario = NuevaSolicitudForm()

        self.assertNotIn(
            self.activa,
            formulario.fields["area"].queryset,
        )

        with self.assertRaises(ValidationError):
            formulario.fields["area"].clean(
                self.activa.pk
            )

    def test_reactivar_area_permite_nueva_seleccion(self):
        self.inactiva.estado_area = True
        self.inactiva.save(update_fields=["estado_area"])

        formulario = NuevaSolicitudForm()

        self.assertIn(
            self.inactiva,
            formulario.fields["area"].queryset,
        )

    def test_desactivar_conserva_solicitud_anterior(self):
        solicitud = Solicitud.objects.create(
            solicitante=self.solicitante,
            area=self.activa,
            beneficiario="Nombre Prueba",
            motivo="Solicitud anterior",
            estado=Solicitud.Estado.RECIBIDA,
        )

        self.activa.estado_area = False
        self.activa.save(update_fields=["estado_area"])

        solicitud.refresh_from_db()

        self.assertEqual(solicitud.area_id, self.activa.pk)
        self.assertEqual(
            solicitud.estado,
            Solicitud.Estado.RECIBIDA,
        )
        self.assertEqual(Solicitud.objects.count(), 1)

    def test_simulacion_no_modifica_registros(self):
        anteriores = list(
            AreaAtencion.objects.order_by("pk").values()
        )

        self.ejecutar_configuracion(
            congelar_prueba=True
        )

        posteriores = list(
            AreaAtencion.objects.order_by("pk").values()
        )

        self.assertEqual(anteriores, posteriores)

    def test_crea_cuatro_areas_oficiales(self):
        self.ejecutar_configuracion(aplicar=True)

        nombres = [
            "Psicología",
            "Jurídica",
            "Psicopedagogía",
            "Social",
        ]

        for nombre in nombres:
            self.assertTrue(
                AreaAtencion.objects.filter(
                    nombre_area=nombre
                ).exists()
            )

    def test_areas_nuevas_inicialmente_inactivas(self):
        self.ejecutar_configuracion(aplicar=True)

        for nombre in [
            "Jurídica",
            "Psicopedagogía",
            "Social",
        ]:
            area = AreaAtencion.objects.get(
                nombre_area=nombre
            )

            self.assertFalse(area.estado_area)

    def test_conserva_estado_area_existente(self):
        self.ejecutar_configuracion(aplicar=True)

        self.activa.refresh_from_db()

        self.assertTrue(self.activa.estado_area)

    def test_configuracion_no_duplica_areas(self):
        self.ejecutar_configuracion(aplicar=True)

        anteriores = list(
            AreaAtencion.objects.order_by("pk").values()
        )

        self.ejecutar_configuracion(aplicar=True)

        posteriores = list(
            AreaAtencion.objects.order_by("pk").values()
        )

        self.assertEqual(anteriores, posteriores)

    def test_reconoce_area_sin_tilde(self):
        existente = AreaAtencion.objects.create(
            nombre_area="Juridica",
            descripcion="",
            estado_area=True,
        )

        self.ejecutar_configuracion(aplicar=True)

        existente.refresh_from_db()

        self.assertTrue(existente.estado_area)

        self.assertFalse(
            AreaAtencion.objects.filter(
                nombre_area="Jurídica"
            ).exists()
        )

    def test_detecta_duplicados_sin_eliminar(self):
        AreaAtencion.objects.create(
            nombre_area="Psicologia",
            descripcion="",
            estado_area=True,
        )

        anteriores = list(
            AreaAtencion.objects.order_by("pk").values()
        )

        with self.assertRaises(CommandError):
            self.ejecutar_configuracion(aplicar=True)

        posteriores = list(
            AreaAtencion.objects.order_by("pk").values()
        )

        self.assertEqual(anteriores, posteriores)

    def test_congelar_area_prueba_conserva_solicitudes(self):
        self.inactiva.estado_area = True
        self.inactiva.save(update_fields=["estado_area"])

        solicitud = Solicitud.objects.create(
            solicitante=self.solicitante,
            area=self.inactiva,
            beneficiario="Nombre Prueba",
            motivo="Solicitud histórica",
            estado=Solicitud.Estado.RECIBIDA,
        )

        self.ejecutar_configuracion(
            aplicar=True,
            congelar_prueba=True,
        )

        self.inactiva.refresh_from_db()
        solicitud.refresh_from_db()

        self.assertFalse(self.inactiva.estado_area)
        self.assertEqual(solicitud.area_id, self.inactiva.pk)
        self.assertEqual(Solicitud.objects.count(), 1)

    def test_administrador_permite_editar_estado(self):
        configuracion = admin.site._registry[AreaAtencion]

        self.assertIn(
            "estado_area",
            configuracion.list_editable,
        )

        self.assertIn(
            "estado_area",
            configuracion.list_display,
        )