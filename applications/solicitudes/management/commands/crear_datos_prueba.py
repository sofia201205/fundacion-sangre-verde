from datetime import date, datetime, time

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from applications.solicitudes.models import (
    AsignacionProfesional,
    Atencion,
    Beneficiario,
    SolicitudAtencion,
    VinculoProfesional,
)
from applications.usuarios.models import AreaAtencion, Rol, Usuario

User = get_user_model()


class Command(BaseCommand):
    help = (
        "Crea datos ficticios para probar JAV01–JAV04 (solo desarrollo local). "
        "No modifica ni elimina registros existentes."
    )

    def _validar_longitudes_usuario(self, spec):
        limites = {
            "nombres": 100,
            "apellidos": 100,
            "rut": 12,
            "ciudad": 100,
            "correo": 254,
            "telefono": 20,
            "tipo": 50,
        }
        for campo, max_len in limites.items():
            if len(spec[campo]) > max_len:
                raise CommandError(
                    f"Valor ficticio inválido para '{campo}' ({spec[campo]!r}): "
                    f"excede {max_len} caracteres."
                )
        if "@" not in spec["correo"]:
            raise CommandError(f"Correo ficticio inválido: {spec['correo']!r}.")

    def _validar_especificaciones(self, profesionales_spec, solicitantes_spec, beneficiarios_spec, solicitudes_spec):
        ruts = [s["rut"] for s in profesionales_spec + solicitantes_spec]
        correos = [s["correo"] for s in profesionales_spec + solicitantes_spec]
        if len(ruts) != len(set(ruts)):
            raise CommandError("RUTs ficticios de usuarios duplicados en la especificación.")
        if len(correos) != len(set(correos)):
            raise CommandError("Correos ficticios de usuarios duplicados en la especificación.")
        benef_ruts = [s["rut"] for s in beneficiarios_spec]
        if len(benef_ruts) != len(set(benef_ruts)):
            raise CommandError("RUTs ficticios de beneficiarios duplicados en la especificación.")

        for spec in profesionales_spec + solicitantes_spec:
            self._validar_longitudes_usuario(spec)

        for spec in beneficiarios_spec:
            for campo, max_len in [
                ("nombres", 100),
                ("apellidos", 100),
                ("rut", 12),
                ("tipo_beneficiario", 50),
                ("vinculo_funcionario", 100),
            ]:
                if len(spec[campo]) > max_len:
                    raise CommandError(
                        f"Beneficiario ficticio inválido para '{campo}' ({spec[campo]!r}): "
                        f"excede {max_len} caracteres."
                    )

        motivos = [s["key_motivo"] for s in solicitudes_spec]
        if len(motivos) != len(set(motivos)):
            raise CommandError("Motivos ficticios de solicitudes duplicados en la especificación.")
        for spec in solicitudes_spec:
            if len(spec["estado_actual"]) > 50:
                raise CommandError(
                    f"estado_actual ficticio excede 50 caracteres: {spec['estado_actual']!r}."
                )

        for nombre in [
            "Psicología (FICTICIA - PRUEBA)",
            "Social (FICTICIA - PRUEBA)",
            "Atención social (FICTICIA - PRUEBA EDICION)",
        ]:
            if len(nombre) > 100:
                raise CommandError(f"nombre_area ficticio excede 100 caracteres: {nombre!r}.")

        for tipo in [
            "Atención histórica FICTICIA (prueba local)",
            "Atención activa FICTICIA (prueba local)",
            "Atención histórica PRUEBA EDICION",
            "Atención activa PRUEBA EDICION",
        ]:
            if len(tipo) > 100:
                raise CommandError(f"tipo_atencion ficticio excede 100 caracteres: {tipo!r}.")

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError(
                "Este comando solo puede ejecutarse cuando DEBUG=True (entorno de desarrollo local)."
            )

        profesionales_spec = [
            {
                "username": "prueba.profesional1",
                "password": "PruebaLocal!JAV01",
                "rut": "90.000.001-1",
                "nombres": "Profesional Uno",
                "apellidos": "Ficticio Prueba",
                "correo": "profesional1.prueba.ficticio@example.local",
                "ciudad": "Ciudad Ficticia",
                "telefono": "+56 9 0000 0001",
                "tipo": "Profesional (ficticio)",
            },
            {
                "username": "prueba.profesional2",
                "password": "PruebaLocal!JAV02",
                "rut": "90.000.002-2",
                "nombres": "Profesional Dos",
                "apellidos": "Ficticio Prueba",
                "correo": "profesional2.prueba.ficticio@example.local",
                "ciudad": "Ciudad Ficticia",
                "telefono": "+56 9 0000 0002",
                "tipo": "Profesional (ficticio)",
            },
            {
                "username": "prueba.profesional3",
                "password": "PruebaLocal!JAV03",
                "rut": "90.000.003-3",
                "nombres": "Profesional Tres",
                "apellidos": "Ficticio Prueba",
                "correo": "profesional3.prueba.ficticio@example.local",
                "ciudad": "Ciudad Ficticia",
                "telefono": "+56 9 0000 0003",
                "tipo": "Profesional (ficticio)",
            },
        ]
        solicitantes_spec = [
            {
                "rut": "90.100.001-1",
                "nombres": "Solicitante Uno",
                "apellidos": "Ficticio Prueba",
                "correo": "solicitante1.prueba.ficticio@example.local",
                "ciudad": "Ciudad Ficticia",
                "telefono": "+56 9 1000 0001",
                "tipo": "Solicitante (ficticio)",
            },
            {
                "rut": "90.100.002-2",
                "nombres": "Solicitante Dos",
                "apellidos": "Ficticio Prueba",
                "correo": "solicitante2.prueba.ficticio@example.local",
                "ciudad": "Ciudad Ficticia",
                "telefono": "+56 9 1000 0002",
                "tipo": "Solicitante (ficticio)",
            },
        ]
        beneficiarios_spec = [
            {
                "rut": "90.200.001-1",
                "nombres": "Beneficiario Uno",
                "apellidos": "Ficticio Prueba",
                "tipo_beneficiario": "Titular (ficticio)",
                "vinculo_funcionario": "N/A - dato ficticio de prueba",
            },
            {
                "rut": "90.200.002-2",
                "nombres": "Beneficiario Dos",
                "apellidos": "Ficticio Prueba",
                "tipo_beneficiario": "Carga (ficticio)",
                "vinculo_funcionario": "Familiar ficticio de prueba",
            },
            {
                "rut": "90.200.003-3",
                "nombres": "Beneficiario Tres",
                "apellidos": "Ficticio Prueba",
                "tipo_beneficiario": "Titular (ficticio)",
                "vinculo_funcionario": "N/A - dato ficticio de prueba",
            },
        ]
        solicitudes_spec_template = [
            {
                "key_motivo": "[FICTICIO PRUEBA JAV01] Solicitud 1 - motivo de prueba",
                "estado_actual": "En atención (ficticio)",
                "fecha_recepcion": timezone.make_aware(datetime(2026, 1, 10, 9, 0)),
                "fecha_asignacion": date(2026, 1, 10),
            },
            {
                "key_motivo": "[FICTICIO PRUEBA JAV02] Solicitud 2 - motivo de prueba",
                "estado_actual": "Asignada (ficticio)",
                "fecha_recepcion": timezone.make_aware(datetime(2026, 1, 11, 10, 30)),
                "fecha_asignacion": date(2026, 1, 11),
            },
            {
                "key_motivo": "[FICTICIO PRUEBA JAV03] Solicitud 3 - motivo de prueba",
                "estado_actual": "En atención (ficticio)",
                "fecha_recepcion": timezone.make_aware(datetime(2026, 1, 12, 11, 0)),
                "fecha_asignacion": date(2026, 1, 12),
            },
            {
                "key_motivo": "[FICTICIO PRUEBA JAV04] Solicitud 4 - motivo de prueba",
                "estado_actual": "Asignada (ficticio)",
                "fecha_recepcion": timezone.make_aware(datetime(2026, 1, 13, 12, 0)),
                "fecha_asignacion": date(2026, 1, 13),
            },
        ]

        self._validar_especificaciones(
            profesionales_spec,
            solicitantes_spec,
            beneficiarios_spec,
            solicitudes_spec_template,
        )

        with transaction.atomic():
            rol_profesional, _ = Rol.objects.get_or_create(
                nombre_rol="Profesional",
                defaults={"descripcion": "Rol profesional (referencia)."},
            )
            rol_solicitante, _ = Rol.objects.get_or_create(
                nombre_rol="Solicitante",
                defaults={"descripcion": "Rol solicitante (referencia)."},
            )

            area_psico, _ = AreaAtencion.objects.get_or_create(
                nombre_area="Psicología (FICTICIA - PRUEBA)",
                defaults={
                    "descripcion": "Área ficticia para pruebas de desarrollo local.",
                    "estado_area": True,
                },
            )
            area_social, _ = AreaAtencion.objects.get_or_create(
                nombre_area="Social (FICTICIA - PRUEBA)",
                defaults={
                    "descripcion": "Área ficticia para pruebas de desarrollo local.",
                    "estado_area": True,
                },
            )

            # Profesionales: obtener/crear sin alterar existentes y validar vínculos antes de crear
            profesionales = []
            credenciales = []
            pares_profesionales = []
            for spec in profesionales_spec:
                usuario, _ = Usuario.objects.get_or_create(
                    rut=spec["rut"],
                    defaults={
                        "rol": rol_profesional,
                        "nombres": spec["nombres"],
                        "apellidos": spec["apellidos"],
                        "ciudad_residencia": spec["ciudad"],
                        "correo": spec["correo"],
                        "telefono": spec["telefono"],
                        "contrasena_hash": "!",
                        "tipo_solicitante": spec["tipo"],
                        "estado_cuenta": True,
                    },
                )
                auth_user, created_user = User.objects.get_or_create(
                    username=spec["username"],
                    defaults={
                        "email": spec["correo"],
                        "is_active": True,
                        "is_staff": False,
                        "is_superuser": False,
                    },
                )
                if created_user:
                    auth_user.set_password(spec["password"])
                    auth_user.save()

                pares_profesionales.append((spec, auth_user, usuario))

            for spec, auth_user, usuario in pares_profesionales:
                vinculo_user = VinculoProfesional.objects.filter(user=auth_user).first()
                vinculo_usuario = VinculoProfesional.objects.filter(usuario=usuario).first()

                if (
                    vinculo_user
                    and vinculo_usuario
                    and vinculo_user.pk != vinculo_usuario.pk
                ):
                    raise CommandError(
                        "Conflicto de VinculoProfesional: la cuenta Django "
                        f"'{auth_user.username}' y el Usuario rut '{usuario.rut}' están "
                        "vinculados a registros distintos. No se realizaron modificaciones."
                    )
                if vinculo_user and vinculo_user.usuario_id != usuario.id_usuario:
                    raise CommandError(
                        "Conflicto de VinculoProfesional: la cuenta Django "
                        f"'{auth_user.username}' ya está vinculada a otro Usuario "
                        f"(id {vinculo_user.usuario_id}) distinto del esperado rut "
                        f"'{usuario.rut}'. No se realizaron modificaciones."
                    )
                if vinculo_usuario and vinculo_usuario.user_id != auth_user.id:
                    raise CommandError(
                        "Conflicto de VinculoProfesional: el Usuario rut "
                        f"'{usuario.rut}' ya está vinculado a otra cuenta Django "
                        f"(id {vinculo_usuario.user_id}) distinta de "
                        f"'{auth_user.username}'. No se realizaron modificaciones."
                    )

            for spec, auth_user, usuario in pares_profesionales:
                if not VinculoProfesional.objects.filter(
                    user=auth_user, usuario=usuario
                ).exists():
                    VinculoProfesional.objects.create(user=auth_user, usuario=usuario)
                profesionales.append(usuario)
                credenciales.append((spec["username"], spec["password"]))

            solicitantes = []
            for spec in solicitantes_spec:
                usuario, _ = Usuario.objects.get_or_create(
                    rut=spec["rut"],
                    defaults={
                        "rol": rol_solicitante,
                        "nombres": spec["nombres"],
                        "apellidos": spec["apellidos"],
                        "ciudad_residencia": spec["ciudad"],
                        "correo": spec["correo"],
                        "telefono": spec["telefono"],
                        "contrasena_hash": "!",
                        "tipo_solicitante": spec["tipo"],
                        "estado_cuenta": True,
                    },
                )
                solicitantes.append(usuario)

            beneficiarios = []
            for i, spec in enumerate(beneficiarios_spec):
                benef, _ = Beneficiario.objects.get_or_create(
                    rut=spec["rut"],
                    defaults={
                        "usuario": None,
                        "nombres": spec["nombres"],
                        "apellidos": spec["apellidos"],
                        "tipo_beneficiario": spec["tipo_beneficiario"],
                        "vinculo_funcionario": spec["vinculo_funcionario"],
                        "funcionario_titular": solicitantes[i % len(solicitantes)],
                    },
                )
                beneficiarios.append(benef)

            asignador = profesionales[0]
            solicitudes_spec = [
                {
                    **solicitudes_spec_template[0],
                    "solicitante": solicitantes[0],
                    "beneficiario": beneficiarios[0],
                    "area": area_psico,
                    "profesional": profesionales[0],
                },
                {
                    **solicitudes_spec_template[1],
                    "solicitante": solicitantes[1],
                    "beneficiario": beneficiarios[1],
                    "area": area_social,
                    "profesional": profesionales[0],
                },
                {
                    **solicitudes_spec_template[2],
                    "solicitante": solicitantes[0],
                    "beneficiario": beneficiarios[2],
                    "area": area_psico,
                    "profesional": profesionales[1],
                },
                {
                    **solicitudes_spec_template[3],
                    "solicitante": solicitantes[1],
                    "beneficiario": beneficiarios[0],
                    "area": area_social,
                    "profesional": profesionales[2],
                },
            ]

            solicitudes = []
            for spec in solicitudes_spec:
                solicitud, _ = SolicitudAtencion.objects.get_or_create(
                    motivo_consulta=spec["key_motivo"],
                    solicitante=spec["solicitante"],
                    defaults={
                        "beneficiario": spec["beneficiario"],
                        "area": spec["area"],
                        "antecedentes": "Antecedentes ficticios de prueba (desarrollo local).",
                        "fecha_hora_recepcion": spec["fecha_recepcion"],
                        "estado_actual": spec["estado_actual"],
                    },
                )
                solicitudes.append((solicitud, spec))

            for solicitud, spec in solicitudes:
                AsignacionProfesional.objects.get_or_create(
                    solicitud=solicitud,
                    profesional=spec["profesional"],
                    defaults={
                        "asignador": asignador,
                        "fecha_asignacion": spec["fecha_asignacion"],
                        "estado_asignacion": "Asignada",
                    },
                )

            # Atenciones: activa e histórica para solicitud 1 (profesional 1),
            # activa para solicitud 3 (profesional 2). Solicitudes 2 y 4 sin atención.
            sol1, spec1 = solicitudes[0]
            sol3, spec3 = solicitudes[2]

            Atencion.objects.get_or_create(
                solicitud=sol1,
                activa=False,
                tipo_atencion="Atención histórica FICTICIA (prueba local)",
                defaults={
                    "profesional": spec1["profesional"],
                    "beneficiario": sol1.beneficiario,
                    "fecha_atencion": date(2026, 1, 14),
                    "hora_atencion": time(9, 0),
                },
            )
            Atencion.objects.get_or_create(
                solicitud=sol1,
                activa=True,
                defaults={
                    "profesional": spec1["profesional"],
                    "beneficiario": sol1.beneficiario,
                    "fecha_atencion": date(2026, 1, 20),
                    "hora_atencion": time(10, 0),
                    "tipo_atencion": "Atención activa FICTICIA (prueba local)",
                },
            )
            Atencion.objects.get_or_create(
                solicitud=sol3,
                activa=True,
                defaults={
                    "profesional": spec3["profesional"],
                    "beneficiario": sol3.beneficiario,
                    "fecha_atencion": date(2026, 1, 21),
                    "hora_atencion": time(11, 0),
                    "tipo_atencion": "Atención activa FICTICIA (prueba local)",
                },
            )

            # Solicitudes nuevas PRUEBA EDICION (idempotentes, sin modificar existentes)
            area_social_edicion, _ = AreaAtencion.objects.get_or_create(
                nombre_area="Atención social (FICTICIA - PRUEBA EDICION)",
                defaults={
                    "descripcion": "Área ficticia para pruebas de edición (desarrollo local).",
                    "estado_area": True,
                },
            )

            solicitudes_edicion_spec = [
                {
                    "key_motivo": "[FICTICIO PRUEBA EDICION] Solicitud 1 - Psicología, atención activa editable",
                    "solicitante": solicitantes[0],
                    "beneficiario": beneficiarios[0],
                    "area": area_psico,
                    "profesional": profesionales[0],
                    "estado_actual": "En atención (PRUEBA EDICION)",
                    "fecha_recepcion": timezone.make_aware(datetime(2026, 2, 10, 9, 0)),
                    "fecha_asignacion": date(2026, 2, 10),
                },
                {
                    "key_motivo": "[FICTICIO PRUEBA EDICION] Solicitud 2 - Atención social, sin atención registrada",
                    "solicitante": solicitantes[1],
                    "beneficiario": beneficiarios[1],
                    "area": area_social_edicion,
                    "profesional": profesionales[0],
                    "estado_actual": "Asignada (PRUEBA EDICION)",
                    "fecha_recepcion": timezone.make_aware(datetime(2026, 2, 11, 10, 0)),
                    "fecha_asignacion": date(2026, 2, 11),
                },
                {
                    "key_motivo": "[FICTICIO PRUEBA EDICION] Solicitud 3 - Psicología, atención activa e histórica",
                    "solicitante": solicitantes[0],
                    "beneficiario": beneficiarios[2],
                    "area": area_psico,
                    "profesional": profesionales[1],
                    "estado_actual": "En atención (PRUEBA EDICION)",
                    "fecha_recepcion": timezone.make_aware(datetime(2026, 2, 12, 11, 0)),
                    "fecha_asignacion": date(2026, 2, 12),
                },
                {
                    "key_motivo": "[FICTICIO PRUEBA EDICION] Solicitud 4 - Atención social, atención activa para eliminar",
                    "solicitante": solicitantes[1],
                    "beneficiario": beneficiarios[0],
                    "area": area_social_edicion,
                    "profesional": profesionales[1],
                    "estado_actual": "En atención (PRUEBA EDICION)",
                    "fecha_recepcion": timezone.make_aware(datetime(2026, 2, 13, 12, 0)),
                    "fecha_asignacion": date(2026, 2, 13),
                },
            ]

            for spec in solicitudes_edicion_spec:
                if len(spec["key_motivo"]) > 0 and len(spec["estado_actual"]) > 50:
                    raise CommandError(
                        f"estado_actual ficticio excede 50 caracteres: {spec['estado_actual']!r}."
                    )

            solicitudes_edicion = []
            for spec in solicitudes_edicion_spec:
                solicitud, _ = SolicitudAtencion.objects.get_or_create(
                    motivo_consulta=spec["key_motivo"],
                    solicitante=spec["solicitante"],
                    defaults={
                        "beneficiario": spec["beneficiario"],
                        "area": spec["area"],
                        "antecedentes": "Antecedentes ficticios PRUEBA EDICION (desarrollo local).",
                        "fecha_hora_recepcion": spec["fecha_recepcion"],
                        "estado_actual": spec["estado_actual"],
                    },
                )
                solicitudes_edicion.append((solicitud, spec))

            for solicitud, spec in solicitudes_edicion:
                AsignacionProfesional.objects.get_or_create(
                    solicitud=solicitud,
                    profesional=spec["profesional"],
                    defaults={
                        "asignador": asignador,
                        "fecha_asignacion": spec["fecha_asignacion"],
                        "estado_asignacion": "Asignada",
                    },
                )

            sol_e1, spec_e1 = solicitudes_edicion[0]
            sol_e3, spec_e3 = solicitudes_edicion[2]
            sol_e4, spec_e4 = solicitudes_edicion[3]

            # Solicitud 1 PRUEBA EDICION: atención activa editable (profesional 1)
            Atencion.objects.get_or_create(
                solicitud=sol_e1,
                activa=True,
                defaults={
                    "profesional": spec_e1["profesional"],
                    "beneficiario": sol_e1.beneficiario,
                    "fecha_atencion": date(2026, 2, 14),
                    "hora_atencion": time(9, 0),
                    "tipo_atencion": "Atención activa PRUEBA EDICION",
                },
            )

            # Solicitud 3 PRUEBA EDICION: histórica + activa (profesional 2)
            Atencion.objects.get_or_create(
                solicitud=sol_e3,
                activa=False,
                tipo_atencion="Atención histórica PRUEBA EDICION",
                defaults={
                    "profesional": spec_e3["profesional"],
                    "beneficiario": sol_e3.beneficiario,
                    "fecha_atencion": date(2026, 2, 15),
                    "hora_atencion": time(10, 0),
                },
            )
            Atencion.objects.get_or_create(
                solicitud=sol_e3,
                activa=True,
                defaults={
                    "profesional": spec_e3["profesional"],
                    "beneficiario": sol_e3.beneficiario,
                    "fecha_atencion": date(2026, 2, 16),
                    "hora_atencion": time(11, 0),
                    "tipo_atencion": "Atención activa PRUEBA EDICION",
                },
            )

            # Solicitud 4 PRUEBA EDICION: atención activa para probar eliminar (profesional 2)
            Atencion.objects.get_or_create(
                solicitud=sol_e4,
                activa=True,
                defaults={
                    "profesional": spec_e4["profesional"],
                    "beneficiario": sol_e4.beneficiario,
                    "fecha_atencion": date(2026, 2, 17),
                    "hora_atencion": time(12, 0),
                    "tipo_atencion": "Atención activa PRUEBA EDICION",
                },
            )

        self.stdout.write(self.style.SUCCESS("Datos ficticios de prueba creados/verificados."))
        self.stdout.write("Credenciales de desarrollo local (NO usar en producción):")
        for username, password in credenciales:
            self.stdout.write(f"  - usuario: {username} | contraseña: {password}")