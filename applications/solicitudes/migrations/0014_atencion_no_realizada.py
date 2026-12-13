from django.db import migrations, models


class Migration(migrations.Migration):
    """Distingue las atenciones que no se realizaron de las anuladas."""

    dependencies = [
        ("solicitudes", "0013_atencion_confirmacion"),
    ]

    operations = [
        migrations.AddField(
            model_name="atencion",
            name="no_realizada",
            field=models.BooleanField(default=False),
        ),
    ]
