from django.db import migrations


def convertir_estados(apps, schema_editor):
    Solicitud = apps.get_model("solicitudes", "Solicitud")
    solicitudes = Solicitud.objects.using(
        schema_editor.connection.alias
    )

    solicitudes.filter(estado="pendiente").update(
        estado="recibida"
    )
    solicitudes.filter(estado="en_revision").update(
        estado="revisada"
    )


def revertir_estados(apps, schema_editor):
    Solicitud = apps.get_model("solicitudes", "Solicitud")
    solicitudes = Solicitud.objects.using(
        schema_editor.connection.alias
    )

    solicitudes.filter(estado="recibida").update(
        estado="pendiente"
    )
    solicitudes.filter(estado="revisada").update(
        estado="en_revision"
    )


class Migration(migrations.Migration):
    dependencies = [
        ("solicitudes", "0005_alter_solicitud_estado"),
    ]

    operations = [
        migrations.RunPython(
            convertir_estados,
            revertir_estados,
        ),
    ]