import applications.usuarios.models
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("usuarios", "0006_cargar_rol_solicitante"),
    ]

    operations = [
        migrations.AddField(
            model_name="usuario",
            name="documento_ticar",
            field=models.FileField(
                blank=True,
                max_length=255,
                null=True,
                storage=applications.usuarios.models.almacenamiento_documentos_registro,
                upload_to="registro/%Y/%m/",
                verbose_name="TICAR",
            ),
        ),
        migrations.AddField(
            model_name="usuario",
            name="documento_cedula",
            field=models.FileField(
                blank=True,
                max_length=255,
                null=True,
                storage=applications.usuarios.models.almacenamiento_documentos_registro,
                upload_to="registro/%Y/%m/",
                verbose_name="Cédula de identidad",
            ),
        ),
    ]