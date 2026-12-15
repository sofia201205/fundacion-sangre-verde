from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
from threading import Barrier
from unittest import skipUnless

from django.apps import apps
from django.core.exceptions import ValidationError
from django.db import (
    IntegrityError,
    connection,
    connections,
    transaction,
)
from django.test import TestCase, TransactionTestCase

from applications.usuarios.models import AreaAtencion, Rol

from .admin import BeneficiarioAdminForm
from .models import Beneficiario, Solicitud
from .tests_reserva import crear_usuario
from .validadores import normalizar_rut_beneficiario


class TitularesRutTests(TestCase):

    def setUp(self):
        rol, _ = Rol.objects.get_or_create(
            nombre_rol="Solicitante",
            defaults={"descripcion": ""},
        )

        self.titular = crear_usuario(
            rol, 1, "titular@example.com"
        )

        self.titular.rut = "12345678-5"
        self.titular.save(update_fields=["rut"])

        self.datos = {
            "nombres": "Paula",
            "apellidos": "Prueba",
            "tipo_beneficiario": "Funcionario",
            "vinculo_funcionario": "Titular",
        }

    def test_impide_duplicado_mismo_usuario_rut(self):
        Beneficiario.objects.create(
            usuario=self.titular,
            rut="12345678-5",
            **self.datos,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Beneficiario.objects.create(
                    usuario=self.titular,
                    rut="12345678-5",
                    **self.datos,
                )

        self.assertEqual(Beneficiario.objects.count(), 1)

    def test_reutiliza_titular_existente(self):
        primero, creado1 = Beneficiario.objects.get_or_create(
            usuario=self.titular,
            rut="12345678-5",
            defaults=self.datos,
        )

        segundo, creado2 = Beneficiario.objects.get_or_create(
            usuario=self.titular,
            rut="12345678-5",
            defaults=self.datos,
        )

        self.assertTrue(creado1)
        self.assertFalse(creado2)
        self.assertEqual(primero.pk, segundo.pk)
        self.assertEqual(Beneficiario.objects.count(), 1)

    def test_conserva_datos_titular_existente(self):
        original = Beneficiario.objects.create(
            usuario=self.titular,
            rut="12345678-5",
            **self.datos,
        )

        beneficiario, creado = Beneficiario.objects.get_or_create(
            usuario=self.titular,
            rut="12345678-5",
            defaults={
                **self.datos,
                "nombres": "Nombre diferente",
            },
        )

        self.assertFalse(creado)
        self.assertEqual(beneficiario.pk, original.pk)
        self.assertEqual(beneficiario.nombres, "Paula")

    def test_normaliza_rut_con_puntos(self):
        self.assertEqual(
            normalizar_rut_beneficiario("12.345.678-5"),
            "12345678-5",
        )

    def test_normaliza_rut_sin_guion(self):
        self.assertEqual(
            normalizar_rut_beneficiario("123456785"),
            "12345678-5",
        )

    def test_normaliza_rut_con_espacios(self):
        self.assertEqual(
            normalizar_rut_beneficiario("12 345 678 5"),
            "12345678-5",
        )

    def test_normaliza_k_minuscula(self):
        self.assertEqual(
            normalizar_rut_beneficiario("12.345.670-k"),
            "12345670-K",
        )

    def test_rechaza_digito_verificador_incorrecto(self):
        with self.assertRaises(ValidationError):
            normalizar_rut_beneficiario("12.345.678-9")

    def test_rechaza_rut_con_letras_invalidas(self):
        with self.assertRaises(ValidationError):
            normalizar_rut_beneficiario("12A34567-5")

    def test_rechaza_rut_vacio(self):
        with self.assertRaises(ValidationError):
            normalizar_rut_beneficiario("")

    def test_admin_normaliza_rut(self):
        formulario = BeneficiarioAdminForm(
            data={
                **self.datos,
                "usuario": self.titular.pk,
                "rut": "12.345.678-5",
            }
        )

        self.assertTrue(
            formulario.is_valid(),
            formulario.errors,
        )

        beneficiario = formulario.save()
        beneficiario.refresh_from_db()

        self.assertEqual(beneficiario.rut, "12345678-5")

    def test_admin_rechaza_rut_invalido(self):
        formulario = BeneficiarioAdminForm(
            data={
                **self.datos,
                "usuario": self.titular.pk,
                "rut": "12.345.678-9",
            }
        )

        self.assertFalse(formulario.is_valid())
        self.assertIn("rut", formulario.errors)
        self.assertEqual(Beneficiario.objects.count(), 0)

    def test_admin_impide_duplicado_distinto_formato(self):
        Beneficiario.objects.create(
            usuario=self.titular,
            rut="12345678-5",
            **self.datos,
        )

        formulario = BeneficiarioAdminForm(
            data={
                **self.datos,
                "usuario": self.titular.pk,
                "rut": "12.345.678-5",
            }
        )

        self.assertFalse(formulario.is_valid())
        self.assertIn("__all__", formulario.errors)
        self.assertEqual(Beneficiario.objects.count(), 1)

    def test_admin_permite_editar_mismo_beneficiario(self):
        original = Beneficiario.objects.create(
            usuario=self.titular,
            rut="12345678-5",
            **self.datos,
        )

        formulario = BeneficiarioAdminForm(
            instance=original,
            data={
                **self.datos,
                "usuario": self.titular.pk,
                "rut": "12.345.678-5",
                "nombres": "Nombre actualizado",
            },
        )

        self.assertTrue(
            formulario.is_valid(),
            formulario.errors,
        )

        beneficiario = formulario.save()

        self.assertEqual(beneficiario.pk, original.pk)
        self.assertEqual(beneficiario.rut, "12345678-5")
        self.assertEqual(
            beneficiario.nombres,
            "Nombre actualizado",
        )
        self.assertEqual(Beneficiario.objects.count(), 1)

    def test_migracion_detecta_conflictos_sin_eliminar(self):
        migracion = import_module(
            "applications.solicitudes.migrations."
            "0017_beneficiario_uniq_beneficiario_usuario_rut"
        )

        for rut in ["12345678-5", "12.345.678-5"]:
            Beneficiario.objects.create(
                usuario=self.titular,
                rut=rut,
                **self.datos,
            )

        anteriores = list(
            Beneficiario.objects.order_by("pk").values()
        )

        with connection.schema_editor() as schema_editor:
            with self.assertRaisesRegex(
                RuntimeError,
                "Duplicados encontrados: 1",
            ):
                migracion.verificar_titulares_existentes(
                    apps,
                    schema_editor,
                )

        posteriores = list(
            Beneficiario.objects.order_by("pk").values()
        )

        self.assertEqual(anteriores, posteriores)
        self.assertEqual(len(posteriores), 2)


@skipUnless(
    connection.vendor == "postgresql",
    "Prueba de concurrencia para PostgreSQL",
)
class ConcurrenciaTitularesTests(TransactionTestCase):

    def setUp(self):
        rol, _ = Rol.objects.get_or_create(
            nombre_rol="Solicitante",
            defaults={"descripcion": ""},
        )

        self.titular = crear_usuario(
            rol, 1, "titular@example.com"
        )

        self.titular.rut = "12345678-5"
        self.titular.save(update_fields=["rut"])

        self.area = AreaAtencion.objects.create(
            nombre_area="Psicología",
            descripcion="",
        )

    def test_solicitudes_simultaneas_no_duplican_titular(self):
        barrera = Barrier(2, timeout=15)
        usuario_id = self.titular.pk
        area_id = self.area.pk

        def nombre_simultaneo():
            barrera.wait()
            return "Paula"

        def registrar_solicitud(numero):
            try:
                with transaction.atomic():
                    beneficiario, creado = (
                        Beneficiario.objects.get_or_create(
                            usuario_id=usuario_id,
                            rut="12345678-5",
                            defaults={
                                "nombres": nombre_simultaneo,
                                "apellidos": "Prueba",
                                "tipo_beneficiario": "Funcionario",
                                "vinculo_funcionario": "Titular",
                            },
                        )
                    )

                    solicitud = Solicitud.objects.create(
                        solicitante_id=usuario_id,
                        area_id=area_id,
                        beneficiario=str(beneficiario),
                        beneficiario_registrado=beneficiario,
                        motivo=f"Solicitud simultánea {numero}",
                        estado=Solicitud.Estado.RECIBIDA,
                    )

                    return beneficiario.pk, creado, solicitud.pk

            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executor:
            resultados = list(
                executor.map(registrar_solicitud, [1, 2])
            )

        self.assertEqual(resultados[0][0], resultados[1][0])

        self.assertEqual(
            sum(resultado[1] for resultado in resultados),
            1,
        )

        self.assertEqual(Beneficiario.objects.count(), 1)
        self.assertEqual(Solicitud.objects.count(), 2)

        self.assertEqual(
            Solicitud.objects.filter(
                beneficiario_registrado_id=resultados[0][0]
            ).count(),
            2,
        )