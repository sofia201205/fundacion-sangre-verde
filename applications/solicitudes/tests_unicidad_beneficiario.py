from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest import skipUnless

from django.db import (
    IntegrityError,
    connection,
    connections,
    transaction,
)
from django.test import TestCase, TransactionTestCase

from applications.usuarios.models import AreaAtencion, Rol

from .models import Beneficiario, Solicitud
from .tests_reserva import crear_usuario


class UnicidadBeneficiarioTests(TestCase):

    def setUp(self):
        rol, _ = Rol.objects.get_or_create(
            nombre_rol="Solicitante",
            defaults={"descripcion": ""},
        )

        self.madre = crear_usuario(
            rol, 1, "madre@example.com"
        )

        self.padre = crear_usuario(
            rol, 2, "padre@example.com"
        )

        self.datos = {
            "nombres": "Camila",
            "apellidos": "Prueba",
            "tipo_beneficiario": "Familiar",
            "vinculo_funcionario": "Hija",
        }

    def test_impide_duplicado_mismo_titular_rut(self):
        Beneficiario.objects.create(
            funcionario_titular=self.madre,
            rut="12345678-5",
            **self.datos,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Beneficiario.objects.create(
                    funcionario_titular=self.madre,
                    rut="12345678-5",
                    **self.datos,
                )

        self.assertEqual(Beneficiario.objects.count(), 1)

    def test_permite_mismo_hijo_distintos_titulares(self):
        primero = Beneficiario.objects.create(
            funcionario_titular=self.madre,
            rut="12345678-5",
            **self.datos,
        )

        segundo = Beneficiario.objects.create(
            funcionario_titular=self.padre,
            rut="12345678-5",
            **self.datos,
        )

        self.assertNotEqual(primero.pk, segundo.pk)
        self.assertEqual(Beneficiario.objects.count(), 2)

    def test_permite_distintos_hijos_mismo_titular(self):
        for rut in ["12345678-5", "11111111-1"]:
            Beneficiario.objects.create(
                funcionario_titular=self.madre,
                rut=rut,
                **self.datos,
            )

        self.assertEqual(
            Beneficiario.objects.filter(
                funcionario_titular=self.madre
            ).count(),
            2,
        )

    def test_reutiliza_beneficiario_existente(self):
        primero, creado1 = Beneficiario.objects.get_or_create(
            funcionario_titular=self.madre,
            rut="12345678-5",
            defaults=self.datos,
        )

        segundo, creado2 = Beneficiario.objects.get_or_create(
            funcionario_titular=self.madre,
            rut="12345678-5",
            defaults=self.datos,
        )

        self.assertTrue(creado1)
        self.assertFalse(creado2)
        self.assertEqual(primero.pk, segundo.pk)
        self.assertEqual(Beneficiario.objects.count(), 1)

    def test_conserva_datos_beneficiario_existente(self):
        original = Beneficiario.objects.create(
            funcionario_titular=self.madre,
            rut="12345678-5",
            **self.datos,
        )

        beneficiario, creado = Beneficiario.objects.get_or_create(
            funcionario_titular=self.madre,
            rut="12345678-5",
            defaults={
                **self.datos,
                "nombres": "Nombre diferente",
            },
        )

        self.assertFalse(creado)
        self.assertEqual(beneficiario.pk, original.pk)
        self.assertEqual(beneficiario.nombres, "Camila")


@skipUnless(
    connection.vendor == "postgresql",
    "Prueba de concurrencia para PostgreSQL",
)
class ConcurrenciaBeneficiarioTests(TransactionTestCase):

    def setUp(self):
        rol, _ = Rol.objects.get_or_create(
            nombre_rol="Solicitante",
            defaults={"descripcion": ""},
        )

        self.titular = crear_usuario(
            rol, 1, "titular@example.com"
        )

        self.area = AreaAtencion.objects.create(
            nombre_area="Psicología",
            descripcion="",
        )

    def test_solicitudes_simultaneas_no_duplican_beneficiario(self):
        barrera = Barrier(2, timeout=15)
        titular_id = self.titular.pk
        area_id = self.area.pk

        def nombre_simultaneo():
            barrera.wait()
            return "Camila"

        def registrar_solicitud(numero):
            try:
                with transaction.atomic():
                    beneficiario, creado = (
                        Beneficiario.objects.get_or_create(
                            funcionario_titular_id=titular_id,
                            rut="12345678-5",
                            defaults={
                                "nombres": nombre_simultaneo,
                                "apellidos": "Prueba",
                                "tipo_beneficiario": "Familiar",
                                "vinculo_funcionario": "Hija",
                            },
                        )
                    )

                    solicitud = Solicitud.objects.create(
                        solicitante_id=titular_id,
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