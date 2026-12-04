from django.db import migrations


def cargar_rol_solicitante(apps, schema_editor):
    Rol = apps.get_model("usuarios", "Rol")
    roles = Rol.objects.using(schema_editor.connection.alias)

    if not roles.filter(nombre_rol__iexact="Solicitante").exists():
        roles.create(nombre_rol="Solicitante")


class Migration(migrations.Migration):

    dependencies = [
        ("usuarios", "0005_usuario_area_coordinacion"),
    ]

    operations = [
        migrations.RunPython(
            cargar_rol_solicitante,
            migrations.RunPython.noop,
        ),
    ]
