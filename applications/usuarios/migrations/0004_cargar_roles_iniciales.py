from django.db import migrations


def cargar_roles_iniciales(apps, schema_editor):
    Rol = apps.get_model("usuarios", "Rol")

    # Administrador general
    administrador = Rol.objects.filter(nombre_rol="Administrador").first()

    if administrador:
        administrador.nombre_rol = "Administrador general"
        administrador.save()
    else:
        Rol.objects.get_or_create(
            nombre_rol="Administrador general"
        )

    # Coordinador de área
    coordinador = Rol.objects.filter(nombre_rol="Coordinador").first()

    if coordinador:
        coordinador.nombre_rol = "Coordinador de área"
        coordinador.save()
    else:
        Rol.objects.get_or_create(
            nombre_rol="Coordinador de área"
        )

    # Profesional
    Rol.objects.get_or_create(
        nombre_rol="Profesional"
    )


class Migration(migrations.Migration):

    dependencies = [
        ("usuarios", "0003_usuario"),
    ]

    operations = [
        migrations.RunPython(cargar_roles_iniciales),
    ]