import re

from django.db import migrations, models


def verificar_beneficiarios_existentes(apps, schema_editor):
    Beneficiario = apps.get_model("solicitudes", "Beneficiario")
    conexion = schema_editor.connection
    base_datos = conexion.alias

    if conexion.vendor == "postgresql":
        tabla = schema_editor.quote_name(
            Beneficiario._meta.db_table
        )
        schema_editor.execute(
            f"LOCK TABLE {tabla} IN SHARE ROW EXCLUSIVE MODE"
        )

    beneficiarios = (
        Beneficiario.objects.using(base_datos)
        .filter(funcionario_titular__isnull=False)
        .values_list("funcionario_titular_id", "rut")
    )

    registros = set()
    duplicados = 0
    formatos_inconsistentes = 0

    for titular_id, rut in beneficiarios.iterator():
        rut_limpio = re.sub(
            r"[.\s-]", "", rut or ""
        ).upper()

        if not re.fullmatch(r"[0-9]{7,8}[0-9K]", rut_limpio):
            formatos_inconsistentes += 1
            continue

        rut_normalizado = (
            f"{rut_limpio[:-1]}-{rut_limpio[-1]}"
        )

        if rut != rut_normalizado:
            formatos_inconsistentes += 1

        clave = (titular_id, rut_normalizado)

        if clave in registros:
            duplicados += 1

        registros.add(clave)

    if duplicados or formatos_inconsistentes:
        raise RuntimeError(
            "No se puede aplicar la restricción de beneficiarios. "
            f"Duplicados encontrados: {duplicados}. "
            f"Formatos inconsistentes: {formatos_inconsistentes}. "
            "Revisar los registros existentes antes de continuar. "
            "No se eliminaron ni modificaron beneficiarios."
        )


class Migration(migrations.Migration):

    dependencies = [
        ("solicitudes", "0015_merge_20261214_1843"),
        ("usuarios", "0006_cargar_rol_solicitante"),
    ]

    operations = [
        migrations.RunPython(
            verificar_beneficiarios_existentes,
            reverse_code=migrations.RunPython.noop,
        ),
        migrations.AddConstraint(
            model_name="beneficiario",
            constraint=models.UniqueConstraint(
                fields=("funcionario_titular", "rut"),
                condition=models.Q(
                    funcionario_titular__isnull=False
                ),
                name="uniq_beneficiario_titular_rut",
            ),
        ),
    ]