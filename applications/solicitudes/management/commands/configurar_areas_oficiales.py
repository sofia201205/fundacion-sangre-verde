import unicodedata

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from applications.usuarios.models import AreaAtencion


AREAS_OFICIALES = (
    "Psicología",
    "Jurídica",
    "Psicopedagogía",
    "Social",
)


def normalizar_nombre(nombre):
    texto = unicodedata.normalize(
        "NFD",
        " ".join(nombre.split()).casefold(),
    )

    return "".join(
        caracter
        for caracter in texto
        if not unicodedata.combining(caracter)
    )


class Command(BaseCommand):
    help = (
        "Configura las áreas oficiales de atención "
        "sin eliminar registros existentes."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--aplicar",
            action="store_true",
            help="Guarda los cambios en la base de datos.",
        )

        parser.add_argument(
            "--congelar-prueba",
            action="store_true",
            help="Desactiva el área denominada Área de prueba.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        aplicar = options["aplicar"]
        congelar_prueba = options["congelar_prueba"]

        if aplicar:
            self.stdout.write("Aplicando configuración.")
        else:
            self.stdout.write(
                "SIMULACIÓN: no se modificarán registros."
            )

        existentes = {}

        areas = AreaAtencion.objects.select_for_update().all()

        for area in areas:
            clave = normalizar_nombre(area.nombre_area)
            existentes.setdefault(clave, []).append(area)

        nombres = list(AREAS_OFICIALES)

        if congelar_prueba:
            nombres.append("Área de prueba")

        for nombre in nombres:
            coincidencias = existentes.get(
                normalizar_nombre(nombre),
                [],
            )

            if len(coincidencias) > 1:
                raise CommandError(
                    f"Existen áreas duplicadas para {nombre}. "
                    "Se requiere revisión manual."
                )

        for nombre in AREAS_OFICIALES:
            clave = normalizar_nombre(nombre)
            coincidencias = existentes.get(clave, [])

            if coincidencias:
                area = coincidencias[0]

                estado = (
                    "Activa"
                    if area.estado_area
                    else "Inactiva"
                )

                self.stdout.write(
                    f"CONSERVAR: {area.nombre_area} - {estado}"
                )

            else:
                if aplicar:
                    AreaAtencion.objects.create(
                        nombre_area=nombre,
                        descripcion="",
                        estado_area=False,
                    )

                self.stdout.write(
                    f"CREAR: {nombre} - Inactiva"
                )

        if congelar_prueba:
            clave = normalizar_nombre("Área de prueba")
            coincidencias = existentes.get(clave, [])

            if coincidencias:
                area = coincidencias[0]

                if area.estado_area:
                    if aplicar:
                        area.estado_area = False
                        area.save(update_fields=["estado_area"])

                    self.stdout.write(
                        "DESACTIVAR: Área de prueba"
                    )
                else:
                    self.stdout.write(
                        "CONSERVAR: Área de prueba - Inactiva"
                    )

        if aplicar:
            self.stdout.write(
                self.style.SUCCESS(
                    "Configuración completada sin eliminar registros."
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    "Simulación completada sin modificar registros."
                )
            )