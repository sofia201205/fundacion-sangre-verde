import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        (
            "solicitudes",
            "0009_merge_0003_accesosolicitudes_0008_asignacionsolicitud",
        ),
    ]

    operations = [
        migrations.AddField(
            model_name="solicitudatencion",
            name="solicitud_origen",
            field=models.OneToOneField(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="solicitud_atencion",
                to="solicitudes.solicitud",
            ),
        ),
    ]