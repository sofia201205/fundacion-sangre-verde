from django.db import migrations, models


class Migration(migrations.Migration):
    """Agrega la confirmación de la atención por parte del profesional.

    Las atenciones que ya existían quedan sin confirmar (realizada=False). Si su fecha ya pasó,
    aparecen como "Por confirmar" y el profesional indica si se realizó o no. Así ninguna queda
    registrada como realizada sin que el profesional lo confirme.
    """

    dependencies = [
        ("solicitudes", "0012_disponibilidadprofesional"),
    ]

    operations = [
        migrations.AddField(
            model_name="atencion",
            name="realizada",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="atencion",
            name="fecha_confirmacion",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
