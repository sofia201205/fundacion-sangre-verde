from django.db import migrations


def crear_profesional_si_falta(apps, schema_editor):
    Profesional = apps.get_model("voluntarios", "Profesional")
    nombre_tabla = Profesional._meta.db_table

    tablas_existentes = schema_editor.connection.introspection.table_names()

    if nombre_tabla not in tablas_existentes:
        schema_editor.create_model(Profesional)


class Migration(migrations.Migration):

    dependencies = [
        ("voluntarios", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            crear_profesional_si_falta,
            migrations.RunPython.noop,
        ),
    ]